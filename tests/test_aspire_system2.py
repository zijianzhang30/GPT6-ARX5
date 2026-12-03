"""Exercise the System 2 wire and guarded host adapter with no hardware."""
from concurrent.futures import ThreadPoolExecutor
from io import StringIO
import json
from pathlib import Path
import queue
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from aspire_review import (L2_01_HANDOFF_TOOL, L2_01_RETURN_TOOL, L2_01_SWITCH_FROM, MOTION_WIRE_PREFIX,
                           AspireRequest, AspireReview, review_socket)
from r5_sequential_trial import WorkingArmGate
from tools.aspire_system2_mcp import LegacyReview, host_call, list_tools, main, rpc
from workbench_arms import WORKBENCH_PROFILE_ARM


def pose_request(observation_id, frame='right_base', arm='right'):
    return AspireRequest('v2.cap_move_to_pose', {'arm': arm, 'observation_id': observation_id, 'note': 'mock',
        'target_pose': {'position': [.2, .1, .3], 'quaternion_wxyz': [.5, .5, -.5, -.5], 'frame': frame}})


def gripper_request(observation_id):
    return AspireRequest('v2.cap_set_gripper',
                         {'arm': 'right', 'observation_id': observation_id, 'note': 'mock', 'position': .6})


def packet(sequence, images=None):
    arms = {side: {'channel': channel, 'measured_tcp': [.1, .2, .3, -.5, .5, -.5, .5], 'joints_deg': [0]*6,
                   'opening': .65, 'measured_opening': .61, 'bounds': [.6, .7],
                   'health': {'owner': 'private-owner'}}
            for side, channel in (('left', 'can0'), ('right', 'can1'))}
    return {'observation': sequence, 'arms': arms, 'images': images or dict.fromkeys(('top', 'left', 'right'), '/unused')}


def result(profile='left'):
    return {'arms': {profile: {'control_state': 'holding',
                              'settle': {'settled': True, 'partial_tracking_accepted': True}}}}


class AspireReviewTests(unittest.TestCase):
    def test_l2_01_switch_rejects_expired_observation(self):
        host = AspireReview(True, l2_01_handoff=True)
        working = WorkingArmGate(WORKBENCH_PROFILE_ARM['right'])
        with patch('aspire_review.time.monotonic', side_effect=(100., 131.)):
            host.observe(lambda: packet(1))
            with self.assertRaisesRegex(ValueError, 'fresh observation'):
                host.switch_l2_01_arm(L2_01_HANDOFF_TOOL,
                                      {'observation_id': '1', 'note': 'Clear and secure'}, working, {})
        self.assertEqual(working.side, WORKBENCH_PROFILE_ARM['right'])

    def test_default_observes_and_rejects_motion(self):
        host = AspireReview(False)
        execute = Mock()
        observation = host.dispatch(AspireRequest('observe', {}), lambda: packet(1), execute, 'left')
        state = observation['observation']['state']['left']
        self.assertEqual((state['frame'], state['channel']), ('left_base', 'can1'))
        self.assertEqual(observation['observation']['state']['right']['channel'], 'can0')
        self.assertEqual(state['tcp_quaternion_wxyz'], [.5, -.5, .5, -.5])
        self.assertEqual(state['gripper_measured_normalized'], .61)
        self.assertNotIn('private-owner', json.dumps(observation))
        with self.assertRaisesRegex(ValueError, 'explicit host'):
            host.dispatch(pose_request('1'), lambda: packet(2), execute, 'left')
        execute.assert_not_called()

    def test_pose_conversion_single_arm_and_receipt(self):
        host = AspireReview(True)
        host.observe(lambda: packet(1))
        execute = Mock(return_value=result())
        receipt = host.dispatch(pose_request('1'), lambda: packet(2), execute, 'left')
        execute.assert_called_once_with({'tool': 'move_to', 'arguments': {
            'target': {'left': {'pose_xyzquat': [.2, .1, .3, .5, -.5, -.5, .5]}, 'right': None}, 'note': 'mock'}})
        self.assertEqual(receipt['status'], 'review_completed')
        self.assertEqual(receipt['receipt']['arm'], 'right')
        self.assertEqual(receipt['receipt']['channel'], 'can0')
        self.assertTrue(receipt['receipt']['settle']['partial_tracking_accepted'])
        self.assertFalse(receipt['receipt']['grasp_verified'])
        self.assertFalse(receipt['receipt']['collision_checked'])
        self.assertEqual(receipt['observation']['observation_id'], '2')
        with self.assertRaisesRegex(ValueError, 'fresh observation'):
            host.dispatch(pose_request('1'), lambda: packet(3), execute, 'left')
        self.assertEqual(execute.call_count, 1)

    def test_pose_correction_receipt_carries_fresh_observation_for_next_action(self):
        host = AspireReview(True)
        host.observe(lambda: packet(1))
        missed = result()
        missed['arms']['left']['settle'] = {'settled': False, 'reason': 'position_not_reached'}
        execute = Mock(side_effect=[missed, result()])

        receipt = host.dispatch(pose_request('1'), lambda: packet(2), execute, 'left')

        self.assertTrue(receipt['ok'])
        self.assertEqual(receipt['status'], 'correction_required')
        self.assertFalse(receipt['receipt']['settle']['settled'])
        self.assertEqual(receipt['receipt']['control_state'], 'holding')
        self.assertEqual(receipt['observation']['observation_id'], '2')
        with self.assertRaisesRegex(ValueError, 'fresh observation'):
            host.dispatch(pose_request('1'), lambda: packet(3), execute, 'left')
        followup = host.dispatch(pose_request('2'), lambda: packet(3), execute, 'left')
        self.assertEqual(followup['status'], 'review_completed')
        self.assertEqual(execute.call_count, 2)

    def test_gripper_and_rejection_consume_observation(self):
        host = AspireReview(True)
        host.observe(lambda: packet(1))
        execute = Mock(side_effect=ValueError('gripper guard'))
        with self.assertRaisesRegex(ValueError, 'gripper guard'):
            host.dispatch(gripper_request('1'), lambda: packet(2), execute, 'left')
        execute.assert_called_once_with({'tool': 'set_gripper', 'arguments': {
            'positions': {'left': .6, 'right': None}, 'note': 'mock'}})
        with self.assertRaisesRegex(ValueError, 'fresh observation'):
            host.dispatch(gripper_request('1'), lambda: packet(2), execute, 'left')
        self.assertEqual(execute.call_count, 1)

    def test_rejects_sim_replay_wrong_arm_and_nonfinite(self):
        host = AspireReview(True)
        host.observe(lambda: packet(1))
        execute = Mock()
        invalid = [pose_request('1', 'world'), pose_request('1', 'left_base'),
                   AspireRequest('cap_set_gripper', gripper_request('1').arguments),
                   AspireRequest('cap_set_gripper', {'arm': 'left', 'position': 0.})]
        bad = pose_request('1')
        bad.arguments['target_pose']['position'][0] = float('nan')
        invalid.append(bad)
        overlarge = pose_request('1')
        overlarge.arguments['target_pose']['position'][0] = 10**400
        invalid.append(overlarge)
        for request in invalid:
            with self.assertRaises(ValueError):
                host.dispatch(request, lambda: packet(2), execute, 'left')
        with self.assertRaisesRegex(ValueError, 'Provide arm=left'):
            host.dispatch(pose_request('1'), lambda: packet(2), execute, 'right')
        execute.assert_not_called()

    def test_left_command_routes_to_can1_and_requires_channel_checked_feedback(self):
        host = AspireReview(True)
        observation = packet(1, dict(top='/overview', left='/can0', right='/can1'))
        execute = Mock(return_value=result('right'))
        initial = host.observe(lambda: observation)
        self.assertEqual(initial['images']['left_wrist'], '/can1')
        self.assertEqual(initial['images']['right_wrist'], '/can0')
        confirmation = host.dispatch(pose_request('1', 'left_base', 'left'),
                                     lambda: packet(2), execute, 'right')
        target = execute.call_args.args[0]['arguments']['target']
        self.assertIsNone(target['left'])
        self.assertIsNotNone(target['right'])
        self.assertEqual(confirmation['receipt']['channel'], 'can1')
        observation['arms']['right']['channel'] = 'can0'
        with self.assertRaisesRegex(ValueError, 'Expected left feedback from can1'):
            host.observe(lambda: observation)
        self.assertIsNone(host.current)

    def test_failed_post_action_capture_does_not_reuse_old_snapshot(self):
        host = AspireReview(True)
        host.observe(lambda: packet(1))
        execute = Mock(return_value=result())
        capture = Mock(side_effect=ValueError('camera lost'))
        with self.assertRaisesRegex(RuntimeError, 'Post-action observation failed'):
            host.dispatch(pose_request('1'), capture, execute, 'left')
        self.assertIsNone(host.current)
        execute.assert_called_once()


class StdioTests(unittest.TestCase):
    def test_l2_01_mcp_switches_require_fresh_views_and_powered_hold(self):
        host = AspireReview(True, l2_01_handoff=True)
        working = WorkingArmGate(WORKBENCH_PROFILE_ARM['right'])
        execute = Mock(side_effect=[result('left'), result('right'), result('left')])
        held = dict(enabled=True, moving=False, control_state='holding',
                    policy_trajectory_active=False)
        states = {'left': held, 'right': held}

        with TemporaryDirectory() as tmp:
            image = Path(tmp) / 'mock.jpg'
            image.write_bytes(b'\xff\xd8mock')
            images = dict.fromkeys(('top', 'left', 'right'), str(image))
            packets = (packet(n, images) for n in range(1, 9))

            def transport(path, tool, arguments):
                switch = tool.removeprefix(MOTION_WIRE_PREFIX)
                if tool.startswith(MOTION_WIRE_PREFIX) and switch in L2_01_SWITCH_FROM:
                    return host.switch_l2_01_arm(switch, arguments, working, states)
                return host.dispatch(AspireRequest(tool, arguments), lambda: next(packets),
                                     execute, working.side)

            def call(tool, arguments=None):
                request = {'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call', 'params': {
                    'name': tool, 'arguments': arguments or {}}}
                return rpc(request, Path(tmp) / 'aspire.sock', True, task='L2-01')['result']

            with patch('tools.aspire_system2_mcp.host_call', side_effect=transport) as wire:
                task = call('r5_task')['structuredContent']
                self.assertEqual(task['manipulation_arms'], ['right'])
                self.assertIn(L2_01_HANDOFF_TOOL, task['instruction'])
                self.assertIn(L2_01_RETURN_TOOL, task['instruction'])
                listing = {'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list'}
                tools = rpc(listing, Path(tmp) / 'aspire.sock', True, task='L2-01')['result']['tools']
                self.assertLessEqual(set(L2_01_SWITCH_FROM), {tool['name'] for tool in tools})
                graph = call('get_capability_graph')['structuredContent']
                self.assertLessEqual(set(L2_01_SWITCH_FROM), {tool['name'] for tool in graph['tools']})
                first = call('observe')['structuredContent']
                self.assertEqual(first['image_cameras'], ['overview', 'left_wrist', 'right_wrist'])
                return_args = {'observation_id': '1', 'note': 'Tip visible and both parts held separately'}
                self.assertTrue(call(L2_01_RETURN_TOOL, return_args)['isError'])
                self.assertTrue(call('cap_move_to_pose',
                                     pose_request('1', 'left_base', 'left').arguments)['isError'])
                right = call('cap_move_to_pose', pose_request('1').arguments)['structuredContent']
                self.assertEqual(right['receipt']['channel'], 'can0')

                wire.reset_mock()
                self.assertTrue(call('confirm-l2-01-handoff')['isError'])
                wire.assert_not_called()
                handoff_args = {'observation_id': '1', 'note': 'Capped marker clear of support and secure in right grip'}
                self.assertIn('fresh observation', call(L2_01_HANDOFF_TOOL, handoff_args)
                              ['structuredContent']['message'])
                handoff_args['observation_id'] = '2'
                self.assertTrue(call(L2_01_HANDOFF_TOOL, {**handoff_args, 'note': ' '})['isError'])
                states['right'] = {**held, 'moving': True}
                self.assertIn('Both arms must be stationary', call(L2_01_HANDOFF_TOOL, handoff_args)
                              ['structuredContent']['message'])
                self.assertEqual(working.side, WORKBENCH_PROFILE_ARM['right'])

                states['right'] = held
                handoff_args['observation_id'] = call('observe')['structuredContent']['observation']['observation_id']
                selection = call(L2_01_HANDOFF_TOOL, handoff_args)['structuredContent']
                self.assertEqual((selection['status'], selection['motion_arm'], selection['channel']),
                                 ('arm_selected', 'left', 'can1'))
                self.assertEqual(call('r5_task')['structuredContent']['manipulation_arms'], ['left'])
                self.assertTrue(call(L2_01_HANDOFF_TOOL, handoff_args)['isError'])
                stale = call('cap_move_to_pose', pose_request('3', 'left_base', 'left').arguments)
                self.assertIn('fresh observation', stale['structuredContent']['message'])
                self.assertEqual(execute.call_count, 1)
                after = call('observe')['structuredContent']
                self.assertEqual(after['image_cameras'], ['overview', 'left_wrist', 'right_wrist'])
                left = call('cap_move_to_pose', pose_request('4', 'left_base', 'left').arguments)
                self.assertEqual(left['structuredContent']['receipt']['channel'], 'can1')

                return_args['observation_id'] = '4'
                self.assertIn('fresh observation', call(L2_01_RETURN_TOOL, return_args)
                              ['structuredContent']['message'])
                return_args['observation_id'] = '5'
                states['left'] = {**held, 'moving': True}
                self.assertIn('Both arms must be stationary', call(L2_01_RETURN_TOOL, return_args)
                              ['structuredContent']['message'])
                self.assertEqual(working.side, WORKBENCH_PROFILE_ARM['left'])
                states['left'] = held
                return_args['observation_id'] = call('observe')['structuredContent']['observation']['observation_id']
                selection = call(L2_01_RETURN_TOOL, return_args)['structuredContent']
                self.assertEqual((selection['status'], selection['channel']), ('arm_selected', 'can0'))
                self.assertEqual(call('r5_task')['structuredContent']['manipulation_arms'], ['right'])
                self.assertEqual(execute.call_count, 2)
                stale = call('cap_move_to_pose', pose_request('6').arguments)
                self.assertIn('fresh observation', stale['structuredContent']['message'])
                after_return = call('observe')['structuredContent']['observation']['observation_id']
                handoff_args['observation_id'] = after_return
                self.assertIn('has already been completed', call(L2_01_HANDOFF_TOOL, handoff_args)
                              ['structuredContent']['message'])
                right = call('cap_move_to_pose', pose_request(after_return).arguments)['structuredContent']
                self.assertEqual(right['receipt']['channel'], 'can0')

        self.assertIsNone(execute.call_args_list[0].args[0]['arguments']['target']['right'])
        self.assertIsNone(execute.call_args_list[1].args[0]['arguments']['target']['left'])
        self.assertIsNone(execute.call_args_list[2].args[0]['arguments']['target']['right'])

    def test_l2_01_switches_are_unavailable_on_old_hosts_or_other_sessions(self):
        old_host = {'ok': True, 'protocol': 2, 'motion_arm': 'left', 'motion_frame': 'left_base',
                    'motion_enabled': True, 'l2_01_handoff': True}
        path = Path('/unused/aspire.sock')
        listing = {'jsonrpc': '2.0', 'id': 1, 'method': 'tools/list'}
        for tool in L2_01_SWITCH_FROM:
            with self.subTest(tool=tool):
                request = {'jsonrpc': '2.0', 'id': 2, 'method': 'tools/call', 'params': {
                    'name': tool, 'arguments': {'observation_id': '1', 'note': 'test'}}}
                with patch('tools.aspire_system2_mcp.host_call', return_value=old_host) as transport:
                    tools = rpc(listing, path, True, task='L2-01')['result']['tools']
                    self.assertNotIn(tool, {spec['name'] for spec in tools})
                    rejected = rpc(request, path, True, task='L2-01')['result']
                    self.assertIn('updated motion-enabled', rejected['structuredContent']['message'])
                    self.assertEqual([entry.args[1] for entry in transport.call_args_list],
                                     ['capabilities', 'capabilities'])
                with patch('tools.aspire_system2_mcp.host_call') as transport:
                    self.assertTrue(rpc(request, path, False, task='L2-01')['result']['isError'])
                    self.assertTrue(rpc(request, path, True, task='L3-01')['result']['isError'])
                    transport.assert_not_called()

    def test_l2_01_rejects_motion_with_a_host_without_the_attended_handoff(self):
        host = {'ok': True, 'protocol': 2, 'motion_arm': 'right',
                'motion_frame': 'right_base', 'motion_enabled': True}
        move = {'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call', 'params': {
            'name': 'cap_move_to_pose', 'arguments': pose_request('1').arguments}}
        path = Path('/unused/aspire.sock')
        with patch('tools.aspire_system2_mcp.host_call', return_value=host) as transport:
            denied = rpc(move, path, True, task='L2-01')['result']
        self.assertTrue(denied['isError'])
        self.assertIn('--l2-01-handoff', denied['structuredContent']['message'])
        transport.assert_called_once_with(path, 'capabilities', {})

    @staticmethod
    def bottle_rpc(method, *, name=None, arguments=None, allow_motion=True):
        request = {'jsonrpc': '2.0', 'id': 1, 'method': method}
        if name is not None:
            request['params'] = {'name': name, 'arguments': arguments or {}}
        return rpc(request, Path('/unused/aspire.sock'), allow_motion, task='L3-01')['result']

    def test_bottle_read_only_reports_selected_right_arm_without_motion(self):
        host = {'ok': True, 'protocol': 2, 'motion_arm': 'right',
                'motion_frame': 'right_base', 'motion_enabled': True}
        with patch('tools.aspire_system2_mcp.host_call', return_value=host) as transport:
            task = self.bottle_rpc('tools/call', name='r5_task', allow_motion=False)['structuredContent']
            graph = self.bottle_rpc('tools/call', name='get_capability_graph',
                                    allow_motion=False)['structuredContent']
            tools = self.bottle_rpc('tools/list', allow_motion=False)['tools']
        self.assertEqual(transport.call_count, 2)
        self.assertEqual(task['task'], 'L3-01')
        self.assertEqual(task['manipulation_arms'], [])
        self.assertEqual(task['required_motion_arm'], 'right')
        self.assertEqual(task['host_selected_arm'], 'right')
        self.assertEqual(graph['host_selected_frame'], 'right_base')
        self.assertEqual(graph['arm_channels']['right'], 'can0')
        self.assertFalse(graph['depth_backprojection'])
        self.assertFalse(graph['collision_checked'])
        self.assertFalse(graph['motion_tools_exposed'])
        self.assertEqual({tool['name'] for tool in tools}, {'observe', 'r5_task', 'get_capability_graph'})

    def test_bottle_advertises_motion_only_on_enabled_right_host(self):
        right = {'ok': True, 'protocol': 2, 'motion_arm': 'right',
                 'motion_frame': 'right_base', 'motion_enabled': True}
        for bad_host in ({**right, 'motion_arm': 'left', 'motion_frame': 'left_base'},
                         {**right, 'motion_frame': 'left_base'}, {**right, 'motion_enabled': False},
                         {'ok': False, 'status': 'not_dispatched'}):
            with self.subTest(host=bad_host), patch('tools.aspire_system2_mcp.host_call',
                                                   return_value=bad_host) as transport:
                advertised = self.bottle_rpc('tools/list')['tools']
                self.assertEqual(len(advertised), 3)
                self.assertFalse(self.bottle_rpc('tools/call', name='get_capability_graph')
                                 ['structuredContent']['motion_tools_exposed'])
                denied = self.bottle_rpc('tools/call', name='cap_set_gripper',
                                         arguments=gripper_request('1').arguments)
                self.assertTrue(denied['isError'])
                self.assertIn('motion-enabled host', denied['structuredContent']['message'])
                self.assertEqual([call.args[1] for call in transport.call_args_list], ['capabilities'] * 3)
        with patch('tools.aspire_system2_mcp.host_call', return_value=right):
            tools = {tool['name']: tool['inputSchema']['properties'] for tool in
                     self.bottle_rpc('tools/list')['tools']}
            task = self.bottle_rpc('tools/call', name='r5_task')['structuredContent']
        self.assertEqual(task['manipulation_arms'], ['right'])
        self.assertEqual(tools['cap_move_to_pose']['arm'], {'const': 'right'})
        self.assertEqual(tools['cap_set_gripper']['arm'], {'const': 'right'})
        self.assertEqual(tools['cap_move_to_pose']['target_pose']['properties']['frame'],
                         {'const': 'right_base'})

    def test_bottle_rejects_left_and_non_right_frames_before_any_host_call(self):
        with patch('tools.aspire_system2_mcp.host_call') as transport:
            for name, arguments in (
                    ('cap_move_to_pose', pose_request('1', 'left_base', 'left').arguments),
                    ('cap_move_to_pose', pose_request('1', 'world').arguments),
                    ('cap_move_to_pose', pose_request('1', 'left_base').arguments),
                    ('cap_set_gripper', {**gripper_request('1').arguments, 'arm': 'left'})):
                with self.subTest(name=name, arguments=arguments):
                    denied = self.bottle_rpc('tools/call', name=name, arguments=arguments)
                    self.assertTrue(denied['isError'])
                    self.assertEqual(denied['structuredContent']['status'], 'rejected')
            transport.assert_not_called()

    def test_bottle_forwards_exactly_one_right_request_and_does_not_retry_unknown_result(self):
        right = {'ok': True, 'protocol': 2, 'motion_arm': 'right',
                 'motion_frame': 'right_base', 'motion_enabled': True}
        arguments = pose_request('7').arguments
        with patch('tools.aspire_system2_mcp.host_call', side_effect=[
                right, {'ok': False, 'status': 'outcome_unknown'}]) as transport:
            result = self.bottle_rpc('tools/call', name='cap_move_to_pose', arguments=arguments)
        self.assertTrue(result['isError'])
        self.assertEqual(result['structuredContent']['status'], 'outcome_unknown')
        path = Path('/unused/aspire.sock')
        self.assertEqual([call.args for call in transport.call_args_list], [
            (path, 'capabilities', {}), (path, 'v2.cap_move_to_pose', arguments),
        ])

    def test_task_option_changes_only_task_metadata(self):
        requests = [
            {'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call', 'params': {'name': 'r5_task'}},
            {'jsonrpc': '2.0', 'id': 2, 'method': 'tools/call', 'params': {'name': 'get_capability_graph'}},
        ]
        path = Path('/unused/aspire.sock')
        host = {'ok': True, 'protocol': 2, 'motion_arm': 'left',
                'motion_frame': 'left_base', 'motion_enabled': True}
        results = []
        for extra in ([], ['--task', 'L1-03']):
            stdout = StringIO()
            with patch('sys.argv', ['arx-r5', '--socket', str(path), *extra]), \
                 patch('sys.stdin', StringIO('\n'.join(map(json.dumps, requests)))), \
                 patch('sys.stdout', stdout), \
                 patch('tools.aspire_system2_mcp.host_call', return_value=host) as mock_host:
                main()
            self.assertEqual([entry.args for entry in mock_host.call_args_list], [(path, 'capabilities', {})] * 2)
            results.append([json.loads(line)['result']['structuredContent'] for line in stdout.getvalue().splitlines()])
        (sweep, default_capabilities), (hat, hat_capabilities) = results
        self.assertEqual(sweep['task'], 'L3-04')
        self.assertIn('sweep three blocks into the fixed dustpan', sweep['instruction'])
        self.assertEqual(hat, {
            **sweep, 'task': 'L1-03',
            'instruction': 'Use the physical left arm to hang the hat on the lowest rod through its head opening.',
        })
        self.assertEqual(hat_capabilities, default_capabilities)
        self.assertEqual(hat['manipulation_arms'], [])
        self.assertIs(hat_capabilities['depth_backprojection'], False)
        self.assertIs(hat_capabilities['motion_tools_exposed'], False)

    def test_jelly_only_advertises_motion_on_matching_left_host(self):
        path = Path('/unused/aspire.sock')
        request = {'jsonrpc': '2.0', 'id': 1, 'method': 'tools/list'}
        capabilities = {'ok': True, 'protocol': 2, 'motion_enabled': True}
        left = {**capabilities, 'motion_arm': 'left', 'motion_frame': 'left_base'}
        right = {**capabilities, 'motion_arm': 'right', 'motion_frame': 'right_base'}
        with patch('tools.aspire_system2_mcp.host_call', return_value=left):
            result = rpc(request, path, True, task='L2-06')['result']
        tools = {tool['name']: tool['inputSchema']['properties'] for tool in result['tools']}
        self.assertEqual(tools['cap_move_to_pose']['arm'], {'const': 'left'})
        self.assertEqual(tools['cap_move_to_pose']['target_pose']['properties']['frame'],
                         {'const': 'left_base'})
        self.assertEqual(tools['cap_set_gripper']['arm'], {'const': 'left'})
        request = {'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call', 'params': {
            'name': 'cap_move_to_pose', 'arguments': pose_request('1', 'left_base', 'left').arguments}}
        with patch('tools.aspire_system2_mcp.host_call', return_value=right) as transport:
            denied = rpc(request, path, True, task='L2-06')['result']
        self.assertTrue(denied['isError'])
        transport.assert_called_once_with(path, 'capabilities', {})

    def test_queued_timeout_cancels_undispatched_request(self):
        with TemporaryDirectory(dir='/tmp') as temporary:
            address = Path(temporary) / 'review.sock'
            commands = queue.Queue()
            with patch('aspire_review.HOST_TIMEOUT_S', .01), review_socket(address, commands):
                result = host_call(address, 'observe', {})
                self.assertEqual(result['status'], 'not_dispatched')
                request = commands.get_nowait()
                self.assertFalse(request.reply.set_running_or_notify_cancel())
                self.assertTrue(commands.empty())

    def test_actual_stdio_lifecycle_and_local_socket(self):
        with TemporaryDirectory(dir='/tmp') as temporary:
            root = Path(temporary)
            address = root / 'review.sock'
            pictures = {key: str(root / f'{key}.jpg') for key in ('top', 'left', 'right')}
            for path in pictures.values():
                Path(path).write_bytes(bytes.fromhex('ffd8ffd9'))

            def owner():
                request = commands.get(timeout=5)
                self.assertTrue(request.reply.set_running_or_notify_cancel())
                request.reply.set_result(bridge.dispatch(
                    request, lambda: packet(123, pictures), Mock(), 'left'))

            payload = [
                {'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {'protocolVersion': '2025-06-18'}},
                {'jsonrpc': '2.0', 'method': 'notifications/initialized'},
                {'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list'},
                {'jsonrpc': '2.0', 'id': 3, 'method': 'tools/call',
                 'params': {'name': 'observe', 'arguments': {'cameras': ['left_wrist']}}},
            ]
            bridge, commands = AspireReview(False), queue.Queue()
            cli = Path(__file__).resolve().parents[1] / 'tools' / 'aspire_system2_mcp.py'
            with review_socket(address, commands), ThreadPoolExecutor(max_workers=1) as pool:
                pending = pool.submit(owner)
                process = subprocess.run([sys.executable, str(cli), '--socket', str(address)],
                    input='\n'.join(map(json.dumps, payload)), text=True, capture_output=True, check=True, timeout=10)
                pending.result(timeout=5)
                self.assertEqual(address.stat().st_mode & 0o777, 0o600)
            self.assertFalse(address.exists())
            initialize, tools, observe = (json.loads(line)['result'] for line in process.stdout.splitlines())
            self.assertEqual(initialize['protocolVersion'], '2025-06-18')
            self.assertEqual({tool['name'] for tool in tools['tools']}, {'observe','r5_task','get_capability_graph'})
            self.assertEqual(observe['structuredContent']['image_cameras'], ['left_wrist'])
            self.assertEqual(observe['content'][1], {'type': 'text', 'text': 'camera: left_wrist'})
            self.assertEqual(observe['content'][2]['mimeType'], 'image/jpeg')

    def test_bad_camera_query_and_motion_gate_fail_before_socket_dispatch(self):
        path = Path('/missing/supervised.sock')
        for name, args, allow in (('observe', {'cameras': [['bad']]}, True),
                                  ('cap_set_gripper', {'position': 1}, False)):
            r = rpc({'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call',
                     'params': {'name': name, 'arguments': args}}, path, allow)
            self.assertEqual(r['result']['structuredContent']['status'], 'rejected')
        self.assertEqual(host_call(path, 'observe', {})['status'], 'not_dispatched')
        self.assertTrue(any(tool['name'] == 'cap_move_to_pose' for tool in list_tools(True)))

    def test_v1_bridge_requires_fresh_observation_and_translates_only_the_can0_profile(self):
        bridge = LegacyReview.__new__(LegacyReview)
        bridge.path, bridge.allow_motion, bridge.current = Path('/legacy'), True, None
        def old_observation(identifier):
            return {'ok': True, 'receipt': {}, 'observation': {'observation_id': identifier,
                'state': {'left': {'frame': 'left_base'}, 'right': {'frame': 'right_base'}},
                'images': {'overview': '/top', 'left_wrist': '/can0', 'right_wrist': '/can1'}}}
        with patch('tools.aspire_system2_mcp.host_call',
                   side_effect=[old_observation('1'), old_observation('2')]) as call:
            with self.assertRaisesRegex(ValueError, 'fresh observation'):
                bridge.dispatch(pose_request('1'))
            initial = bridge.dispatch(AspireRequest('observe', {}))
            self.assertEqual(initial['observation']['images']['right_wrist'], '/can0')
            self.assertEqual(initial['observation']['state']['left']['channel'], 'can1')
            with self.assertRaisesRegex(ValueError, 'Provide arm=right'):
                bridge.dispatch(pose_request('1', 'left_base', 'left'))
            receipt = bridge.dispatch(pose_request('1'))['receipt']
            self.assertEqual(receipt, {'arm': 'right', 'channel': 'can0', 'frame': 'right_base'})
            path, name, args = call.call_args.args
            self.assertEqual((path, name, args['arm'], args['target_pose']['frame']),
                             (bridge.path, 'cap_move_to_pose', 'left', 'left_base'))


if __name__ == '__main__':
    unittest.main()
