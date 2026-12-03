# L2-01 — supervised real-robot evaluation prompt

This trial uses the attended ASPIRE review host with one active arm at a time. An on-site operator supervises throughout. The policy can request either phase switch through MCP after reviewing fresh RGB views, and the host checks stationary powered hold on both arms before changing the active arm. Program-triggered switching has been tested offline.

## Operator setup (before giving the prompt to the policy)

1. Follow the [common execution procedure](../skills/arx-r5-tabletop-tasks/references/common-execution.md). Prepare the marker, support, and three RGB views, begin recording, and establish one healthy, operator-attended owner.
2. Start [`tools/held_policy_review.py`](../tools/held_policy_review.py) with `--prepare-idle`, `--working-arm right`, `--aspire-socket` and its socket path, `--aspire-allow-motion`, and `--l2-01-handoff` alongside the station's normal arguments. On the same socket, configure the MCP client with `--task L2-01 --allow-motion`.
3. Verify the physical mappings and all three views. Check that `get_capability_graph` shows the physical right arm and both switch tools. Then give the policy the shared prompt. The operator can also use `confirm-l2-01-handoff` at the existing host terminal after verifying the marker clearance, stable right grip, and stationary hold.

For trials using terminal-only phase selection, start the ordinary single-working-arm mode under the station's reviewed ownership procedure. The operator verifies stationary powered hold and stable grip before selecting the next arm with the appropriate `select-left` or `select-right` profile command. Verify the profile-to-physical mapping live and re-observe before moving.

## Choose the condition

- **Zero-shot:** paste only the shared prompt into a fresh session.
- **Simulation-skill transfer:** paste the shared prompt with the following first sentence: “Before moving, read `l2-01-sim-uncap-skill-v1.md` and use it as guidance, not a trajectory. Do not read prior real-robot task guides or run logs.” The [frozen simulation skill](../skills/arx-r5-tabletop-tasks/references/l2-01-sim-uncap-skill-v1.md) is the only additional task guidance. Do not show the rollout video to the policy in either condition.

## Shared prompt

> Run one attended L2-01 trial: the physical right arm picks up the black capped marker, then the physical left arm grasps the cap and removes it along the marker's axis. Start with both grippers empty and the capped marker on the agreed support. Use an intact, normally seated cap: no manual pre-loosening, pre-grasp, prepositioning in the grippers, or object adjustment during the run. Preserve the initial setup record.
>
> Before motion, confirm the reviewed host, current physical arm-to-channel mapping, correctly identified left and right wrist views, and three fresh RGB feeds. Keep the on-site operator present and all existing protections enabled. For task decisions use only fresh RGB, measured robot and gripper feedback, and current action receipts. Do not use depth, camera calibration, pixel-to-3D, stored poses or trajectories, earlier real-robot task guides, or earlier run logs.
>
> With only the physical right arm active, pick up the whole capped marker by its body. Confirm in three fresh views that the marker cleared its support, the cap remains seated, and the right grasp is stable. Call `l2_01_handoff_to_left` with the latest `observation_id` and a note describing that evidence. Confirm the left-arm selection receipt, then take three fresh views before issuing any left-arm action. Use one reviewed action and receipt at a time. Limit the trial to 90 action requests, including rejected requests, or any stricter station limit.
>
> With only the physical left arm active, grasp the exposed cap and pull along the marker axis as observed in the current views. Keep the right arm holding the body. If a grasp slips, a view becomes stale, or clearance, host state, or tool outcome is uncertain, pause and re-observe; do not override a limit or retry an unknown outcome. On a safety fault, stop and report it to the operator. If a reviewed switch or stationary right-arm hold cannot be maintained, stop and record the blocker.
>
> Score success only when fresh views show the cap fully separated and independently held in the left gripper while the marker body is still held in the right gripper. A partial gap, a cap that moves with the body, or a dropped cap is not a pass. Record phase switches separately from object intervention. Manual assistance with the object does not count as autonomous success. For subsequent supervised cleanup that needs the right arm, call `l2_01_return_to_right` with the latest `observation_id` and a note describing the visible separation and both stable grasps. Confirm the right-arm selection receipt and take three fresh views before issuing a right-arm action.

## Logging and controls

- For each trial, record success or failure, systematic failure stage, any technical interruption or manual object intervention, start and end timestamps, first fresh frame to verified separation (successes only), phase-switch interval and trigger, input/output tokens (cached input if reported), and model cost. Include switch time in end-to-end time and report it separately. Report billed cost if available. For an estimate, retain the applicable model rates and usage breakdown. Unknown values are not zero.
- Per condition: report successes over valid trials and the success rate; list technical interruptions separately with reasons. Fix the model, layout, starting gripper/marker state, phase-switch procedure, limits, and decision budget across conditions.

## Simulation evidence

[Three-view simulation replay](media/l2-01-rgb-system2-keyframe-replay.mp4) (edited recorded keyframes, not continuous or real-time footage). Native scorer: pass at decision 29, axial clearance **8.37 mm**, both pieces retained. **17 min 26 s** from the first usable RGB observation to the terminal receipt. This is a single simulation success, not a real-robot result.
