"""Exercise persistent Cells against the actual local review wire, without motors."""

from contextlib import contextmanager
import json
from pathlib import Path
from queue import Queue
import sys
from tempfile import TemporaryDirectory
from textwrap import dedent
from threading import Thread
import unittest
from unittest.mock import Mock, patch

from PIL import Image

from aspire_review import AspireReview, failure, review_socket
from real_pyrualean import ARXRobot, RealCellToolkit, ReviewBackend
from test_aspire_system2 import packet, result
from tools.run_real_pyrualean import arguments, run


@contextmanager
def mock_host(root, *, motion=True, unknown=False):
    path = root / "review.sock"
    image = root / "camera.jpg"
    Image.new("RGB", (8, 8), "blue").save(image)
    queue = Queue()
    requests = []
    sequence = iter(range(1, 50))
    host = AspireReview(motion)
    actuate = Mock(return_value=result())

    def capture():
        return packet(next(sequence), dict.fromkeys(("top", "left", "right"), str(image)))

    def serve():
        while (request := queue.get()) is not None:
            if not request.reply.set_running_or_notify_cancel():
                continue
            requests.append(request)
            try:
                reply = host.dispatch(request, capture, actuate, "left")
            except ValueError as exc:
                reply = failure("rejected", str(exc))
            if unknown and request.tool.startswith("v2."):
                reply = failure("outcome_unknown", "mock missing post-motion observation")
            request.reply.set_result(reply)

    with review_socket(path, queue):
        worker = Thread(target=serve, daemon=True)
        worker.start()
        try:
            yield path, requests, actuate
        finally:
            queue.put(None)
            worker.join(2)


def cell(toolkit, code):
    return toolkit.execute_tool("python", {"code": code})


class RealPyRUALeanTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def toolkit(self, socket, *, motion=True, max_actions=5):
        backend = ReviewBackend(socket, task="L3-04", arm="right", motion=motion,
                                max_actions=max_actions)
        backend.observe()
        robo = ARXRobot(backend, instruction="Mock task")
        return RealCellToolkit(robo, arm="cells", workspace=self.root / "cells", images="on-demand")

    def cli(self, socket, *extras):
        return arguments(["--socket", str(socket), "--arm", "right", "--task", "L3-04",
                          "--output", str(self.root / "episode"), *extras])

    def test_persistent_cells_map_to_review_wire_and_finish_locks_motion(self):
        with mock_host(self.root) as (socket, requests, actuate):
            toolkit = self.toolkit(socket)
            first = cell(toolkit, "start = robo.state()\n"
                         "goal = np.array(start.working.tcp_position_m) + [.01, 0, 0]\n"
                         "robo.show('right_wrist')")
            self.assertNotIn("exception", first.result)
            self.assertEqual(len(first.images), 1)
            self.assertTrue(first.images[0].startswith(b"\x89PNG"))
            second = cell(toolkit, "move = robo.move_to(goal, note='Clear mock approach')\n"
                          "print(move.status)\n"
                          "if move.settled: print(robo.set_gripper(.6, note='Mock alignment').status)")
            self.assertEqual(second.result["stdout"], "review_completed\nreview_completed\n")
            self.assertEqual(actuate.call_count, 2)
            motion = [request for request in requests if request.tool.startswith("v2.")]
            self.assertEqual([r.arguments["observation_id"] for r in motion], ["2", "3"])
            self.assertEqual(motion[0].arguments["target_pose"]["frame"], "right_base")
            self.assertEqual(motion[0].arguments["target_pose"]["quaternion_wxyz"], [.5, -.5, .5, -.5])
            self.assertIsNone(actuate.call_args_list[0][0][0]["arguments"]["target"]["right"])
            toolkit.execute_tool("finish", {"status": "success", "summary": "model assessment"})
            after = cell(toolkit, "robo.set_gripper(.65, note='Should stay locked')")
            self.assertEqual(after.result["episode_finished"], "agent_finish")
            self.assertFalse(toolkit.robo._reported_success())
            self.assertEqual(actuate.call_count, 2)

    def test_rejection_requires_fresh_observation_and_consumes_budget(self):
        with mock_host(self.root) as (socket, _, actuate):
            toolkit = self.toolkit(socket, max_actions=2)
            actuate.side_effect = [ValueError("Mock planner rejection"), result()]
            move = "robo.move_to([.1,.2,.3], note='Mock request').status"
            self.assertEqual(cell(toolkit, move).result["value"], "'rejected'")
            self.assertEqual(cell(toolkit, move).result["value"], "'observation_required'")
            modified = "robo.state()\nrobo.move_to([.15,.2,.3], note='New mock target').status"
            self.assertEqual(cell(toolkit, modified).result["value"], "'review_completed'")
            self.assertEqual(cell(toolkit, move).result["value"], "'action_budget'")
            self.assertEqual(actuate.call_count, 2)

    def test_unknown_outcome_stops_actions_even_after_new_observation(self):
        with mock_host(self.root, unknown=True) as (socket, _, actuate):
            toolkit = self.toolkit(socket)
            move = "robo.move_to([.1,.2,.3], note='Mock request').status"
            self.assertEqual(cell(toolkit, move).result["value"], "'outcome_unknown'")
            self.assertEqual(cell(toolkit, f"robo.state()\n{move}").result["episode_finished"],
                             "outcome_unknown")
            self.assertEqual(actuate.call_count, 1)

    def test_preflight_and_client_or_host_motion_disabled(self):
        with mock_host(self.root, motion=False) as (socket, requests, actuate):
            receipt = run(self.cli(socket, "--preflight"))
            self.assertFalse(receipt["host_motion_enabled"])
            self.assertEqual([r.tool for r in requests], ["capabilities", "observe"])
            with self.assertRaisesRegex(RuntimeError, "has not enabled motion"):
                self.toolkit(socket)
            with self.assertRaisesRegex(RuntimeError, "Host and task"):
                ReviewBackend(socket, task="L3-04", arm="left", motion=False, max_actions=1)
            toolkit = self.toolkit(socket, motion=False)
            action = cell(toolkit, "robo.set_gripper(.6, note='Mock request').status")
            self.assertEqual(action.result["value"], "'motion_disabled'")
            actuate.assert_not_called()

    def test_online_runtime_with_mock_model_records_requests_and_native_result_separately(self):
        def reply(tool, arguments):
            return 200, {
                "choices": [{"finish_reason": "tool_calls", "message": {"role": "assistant",
                    "tool_calls": [{"id": tool, "type": "function", "function":
                                    {"name": tool, "arguments": json.dumps(arguments)}}]}}],
                "usage": {"prompt_tokens": 10, "completion_tokens": 3},
            }

        post = Mock(side_effect=[
            reply("python", {"code": "start = robo.state()\nrobo.show('overview')"}),
            reply("python", {"code": "print(robo.move_to(start.working.tcp_position_m, note='Mock hold').status)"}),
            reply("finish", {"status": "success", "summary": "Mock model assessment."}),
        ])
        with mock_host(self.root) as (socket, _, actuate):
            args = self.cli(socket, "--enable-motion", "--runtime", "openai", "--base-url",
                            "http://unused.invalid/v1", "--model", "mock", "--budget-s", "15",
                            "--max-cells", "5", "--max-actions", "5")
            receipt = run(args, transport=post)
            self.assertEqual(receipt["generation"]["requests"], 3)
            self.assertEqual(receipt["generation"]["input_tokens"], 30)
            self.assertIsNone(receipt["independent_task_success"])
            self.assertEqual(receipt["finish"]["status"], "success")
            self.assertEqual(receipt["motion_attempts"], 1)
            self.assertTrue((args.output / "last_confirmed" / "right_wrist.png").is_file())
            self.assertTrue((args.output / "actions.jsonl").is_file())
            self.assertEqual(actuate.call_count, 1)

    def test_default_runtime_serves_cells_over_mcp(self):
        codex = self.root / "codex-stub"
        codex.write_text(f"#!{sys.executable}\n" + dedent("""
            import json
            import sys
            from urllib.request import Request, urlopen

            url = next(json.loads(arg.split('=', 1)[1]) for arg in sys.argv
                       if arg.startswith('mcp_servers.pyrualean.url='))
            assert 'ARX R5' in sys.stdin.read()

            def call(seq, method, params):
                request = Request(url, json.dumps({'jsonrpc': '2.0', 'id': seq, 'method': method,
                                                    'params': params}).encode(),
                                  {'Content-Type': 'application/json',
                                   'Accept': 'application/json, text/event-stream'})
                with urlopen(request, timeout=5) as response:
                    return json.load(response)['result']

            def tool(seq, name, arguments):
                result = call(seq, 'tools/call', {'name': name, 'arguments': arguments})
                return json.loads(result['content'][0]['text'])

            tools = call(1, 'tools/list', {})['tools']
            assert {tool['name'] for tool in tools} == {'python', 'finish'}
            assert not next(tool for tool in tools if tool['name'] == 'python')['annotations']['readOnlyHint']
            first = tool(2, 'python', {'code': 'saved = robo.state().working.tcp_position_m'})
            assert 'exception' not in first
            second = tool(3, 'python', {'code': 'robo.move_to(saved, note="Mock hold").status'})
            assert second['value'] == "'review_completed'"
            tool(4, 'finish', {'status': 'success', 'summary': 'Mock assessment.'})
            print(json.dumps({'type': 'turn.completed', 'usage': {'input_tokens': 20, 'output_tokens': 4}}))
        """))
        codex.chmod(0o700)
        with mock_host(self.root) as (socket, _, actuate):
            args = self.cli(socket, "--enable-motion", "--codex-bin", str(codex), "--model", "mock",
                            "--budget-s", "15", "--max-cells", "5", "--max-actions", "5")
            receipt = run(args)
            self.assertEqual(receipt["generation"]["returncode"], 0,
                             (args.output / "codex_stderr.txt").read_text())
            self.assertEqual(receipt["generation"]["input_tokens"], 20)
            self.assertIsNone(receipt["generation"]["requests"])
            self.assertEqual(receipt["stop_reason"], "agent_finish")
            actuate.assert_called_once()

    def test_deadline_latches_before_motion(self):
        with mock_host(self.root) as (socket, _, actuate):
            toolkit = self.toolkit(socket)
            toolkit.robo._backend.deadline = 10
            with patch("real_pyrualean.monotonic", return_value=11):
                after = cell(toolkit, "robo.set_gripper(.6, note='Should stay locked')")
            self.assertEqual(after.result["episode_finished"], "timeout")
            actuate.assert_not_called()
