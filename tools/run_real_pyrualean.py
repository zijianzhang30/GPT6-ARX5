"""Run one PyRUA-Lean Cells episode using the existing attended review host."""

import argparse
from contextlib import suppress
import json
import math
import os
from pathlib import Path
import shutil
import signal
import subprocess
from time import monotonic

from pyrualean._backend import ToolError
from pyrualean.mcp_server import ArmMcpServer
from pyrualean.openai_runtime import run_openai_agent
from pyrualean.play import _agent_environment, _audit_events, _codex_argv, _usage_from_rollouts
from pyrualean.prompt import api_reference

from real_pyrualean import ARXRobot, RealCellToolkit, ReviewBackend
from tools.aspire_system2_mcp import TASK_INSTRUCTIONS
from workbench_arms import ARM_CHANNELS


def _write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _prompt(args, backend, state):
    return f"""# PyRUA-Lean | ARX R5 tabletop episode
Use python(code) to write and execute Python Cells. The namespace persists across Cells
and already has robo, np, math, time, display, and log. Combine related steps in one Cell
and branch on measured feedback. Only request new model-visible images with robo.show(camera)
or display when you need visual evidence. At the end call finish(status, summary).

## Station
The existing review host controls the physical {backend.arm} arm ({state.working.channel}).
TCP targets use metres in {backend.frame} and WXYZ quaternions. The other arm remains stationary.
The initial images are overview, left_wrist, right_wrist, in that order. robo.state() captures
another set. robo.image() and robo.show() use that snapshot or the latest confirmed action
snapshot. This host provides RGB and measured robot feedback. Depth and world maps are unavailable.

The station has checked IK and guarded execution. Check the scene for free space or intended
contact and describe it in each motion note. A completed action receipt concerns robot motion.
Use fresh images to verify the physical object result. After a rejection or request that was not
dispatched, observe before considering another action. A fault hold or an unknown outcome closes
motion for this episode. An independent evaluator will judge task success from the recorded evidence.

Motion requests enabled: {backend.motion}. Budgets: {args.budget_s:g} seconds,
{args.max_cells} Python Cells, {args.max_actions} submitted motion requests.

## Task {args.task}
{TASK_INSTRUCTIONS[args.task]}

## Initial measured state
{state}

## Python API
{api_reference(ARXRobot)}
"""


def _terminate(process):
    if process.poll() is not None:
        return
    with suppress(ProcessLookupError):
        os.killpg(process.pid, signal.SIGTERM)
    try:
        process.wait(timeout=3)
    except subprocess.TimeoutExpired:
        with suppress(ProcessLookupError):
            os.killpg(process.pid, signal.SIGKILL)
        process.wait()


def _run_codex(args, output, toolkit, backend, prompt, images):
    server = ArmMcpServer(toolkit, annotations={
        "readOnlyHint": not backend.motion, "destructiveHint": False, "openWorldHint": False,
    })
    events = output / "codex_events.jsonl"
    env = _agent_environment(codex_home=args.codex_home, api_key_env=args.api_key_env)
    try:
        argv = _codex_argv(
            codex_bin=args.codex_bin, model=args.model, reasoning_effort=args.reasoning,
            mcp_url=server.start(), workspace=toolkit.workspace,
            last_message=output / "last_message.md", images=[str(path) for path in images],
            base_url=args.base_url, api_key_env=args.api_key_env,
        )
        argv[2:2] = [
            "--disable", "shell_tool", "--disable", "plugins", "--disable", "apps",
            "--disable", "skill_search", "-c", 'web_search="disabled"',
            "-c", 'approval_policy="never"', "-c", "mcp_servers.pyrualean.required=true",
        ]
        with events.open("wb") as stdout, (output / "codex_stderr.txt").open("wb") as stderr:
            proc = subprocess.Popen(
                argv, stdin=subprocess.PIPE, stdout=stdout, stderr=stderr, env=env,
                start_new_session=True,
            )
            try:
                with proc.stdin as stdin:
                    with suppress(BrokenPipeError):
                        stdin.write(prompt.encode("utf-8"))
                while proc.poll() is None and not backend.stopped.is_set():
                    remaining = backend.deadline - monotonic()
                    if remaining <= 0:
                        backend.stop("timeout")
                        break
                    backend.stopped.wait(min(0.1, remaining))
                if backend.stop_reason == "agent_finish" and proc.poll() is None:
                    with suppress(subprocess.TimeoutExpired):
                        proc.wait(timeout=max(0, min(3, backend.deadline - monotonic())))
            finally:
                backend.stop("runner_exit")
                _terminate(proc)
    finally:
        server.stop()
    result = _audit_events(events)
    codex_home = env.get("CODEX_HOME", str(Path.home() / ".codex"))
    for key, value in (_usage_from_rollouts(codex_home, result["thread_ids"]) or {}).items():
        result.setdefault(key, value)
    # Codex's aggregate JSON events omit transport attempts, including retries.
    result.update(runtime="codex", requests=None, returncode=proc.returncode)
    return result


def run(args, *, transport=None):
    output = args.output.expanduser().resolve()
    output.mkdir(mode=0o700, parents=True)
    backend = ReviewBackend(
        args.socket.expanduser().absolute(), task=args.task, arm=args.arm,
        motion=args.enable_motion, max_actions=args.max_actions or 0,
    )
    state = backend.observe()
    started = monotonic()
    images = backend.save_snapshot(output / "initial")
    receipt = {
        "task": args.task, "arm": args.arm, "frame": state.working.frame,
        "channel": state.working.channel, "camera_mode": "rgb",
        "host_motion_enabled": backend.motion_enabled_on_host,
    }
    _write_json(output / "preflight.json", receipt)
    if args.preflight:
        return receipt

    backend.deadline = started + args.budget_s
    robo = ARXRobot(backend, instruction=TASK_INSTRUCTIONS[args.task])
    toolkit = RealCellToolkit(
        robo, arm="cells", workspace=output / "cells", max_turns=args.max_cells,
        images="on-demand", feedback="rich",
    )
    prompt = _prompt(args, backend, state)
    (output / "prompt.txt").write_text(prompt, encoding="utf-8")
    generation = {}
    try:
        if args.runtime == "codex":
            generation = _run_codex(args, output, toolkit, backend, prompt, images)
        else:
            generation = run_openai_agent(
                prompt, images, toolkit, model=args.model, base_url=args.base_url,
                api_key=os.environ.get(args.api_key_env or "OPENAI_API_KEY"),
                max_turns=args.max_cells, budget_s=max(0, backend.deadline - monotonic()),
                max_tokens=None, extra_body={"reasoning_effort": args.reasoning},
                out_dir=output, transport=transport,
                on_timeout=lambda: backend.stop("timeout"),
                should_stop=backend.stopped.is_set,
            )
    finally:
        backend.stop("runner_exit")
        backend.save_snapshot(output / "last_confirmed", confirmed=True)
        robo._ledger.write_jsonl(output / "actions.jsonl")
        _write_json(output / "cell_turns.json", toolkit.turns)
        receipt.update(
            model=args.model, reasoning=args.reasoning, runtime=args.runtime,
            motion_enabled=args.enable_motion, max_cells=args.max_cells, max_actions=args.max_actions,
            budget_s=args.budget_s, elapsed_s=round(monotonic() - started, 3),
            motion_attempts=backend.attempts, stop_reason=backend.stop_reason,
            motion_in_flight_at_exit=backend.in_flight.is_set(),
            finish=toolkit.finish, generation=generation, independent_task_success=None,
        )
        _write_json(output / "result.json", receipt)
    return receipt


def arguments(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--socket", required=True, type=Path)
    parser.add_argument("--task", required=True, choices=TASK_INSTRUCTIONS)
    parser.add_argument("--arm", required=True, choices=ARM_CHANNELS)
    parser.add_argument("--output", required=True, type=Path, help="New directory for one episode.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--preflight", action="store_true", help="Capture RGB and state without GPT or motion.")
    mode.add_argument("--enable-motion", action="store_true", help="Permit reviewed motion on a motion-enabled host.")
    parser.add_argument("--runtime", choices=("codex", "openai"), default="codex")
    parser.add_argument("--codex-bin", default="codex")
    parser.add_argument("--codex-home")
    parser.add_argument("--model")
    parser.add_argument("--reasoning", default="medium")
    parser.add_argument("--base-url")
    parser.add_argument("--api-key-env")
    parser.add_argument("--budget-s", type=float)
    parser.add_argument("--max-cells", type=int)
    parser.add_argument("--max-actions", type=int)
    args = parser.parse_args(argv)
    if args.preflight:
        return args
    if (not args.model or not args.budget_s or not math.isfinite(args.budget_s) or args.budget_s <= 0
            or not args.max_cells or args.max_cells <= 0 or not args.max_actions or args.max_actions <= 0):
        parser.error("Episodes require --model and positive --budget-s, --max-cells, --max-actions.")
    if args.runtime == "openai" and not args.base_url:
        parser.error("--runtime openai requires --base-url.")
    if args.runtime == "codex" and not shutil.which(args.codex_bin):
        parser.error(f"Cannot find Codex executable: {args.codex_bin}")
    return args


def main(argv=None):
    args = arguments(argv)
    try:
        result = run(args)
    except (RuntimeError, ValueError, OSError, ToolError) as exc:
        raise SystemExit(str(exc)) from None
    print(args.output.resolve())
    generation = result.get("generation", {})
    return int(result.get("stop_reason") in ("fault_hold", "outcome_unknown", "timeout")
               or generation.get("status") in ("error", "malformed", "timeout")
               or (result.get("finish") is None and bool(generation.get("returncode"))))


if __name__ == "__main__":
    raise SystemExit(main())
