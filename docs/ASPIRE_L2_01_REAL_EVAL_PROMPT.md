# L2-01 — supervised real-robot evaluation prompt

**Not yet validated on hardware.** This trial uses the existing attended review host in ordinary single-working-arm mode, not the ASPIRE socket. There is no bimanual MCP workflow on the current branch. An on-site operator must supervise throughout; only that operator can approve a phase change after verifying both arms remain in powered stationary hold. Do not interpret raw terminal side labels as physical sides.

## Operator setup (before giving the prompt to the policy)

1. Follow the repository's [common execution procedure](../skills/arx-r5-tabletop-tasks/references/common-execution.md). Prepare the agreed marker, support, and three RGB views and begin recording. Establish one healthy, operator-attended owner using [`tools/held_policy_review.py`](../tools/held_policy_review.py) in ordinary single-working-arm mode. Use the station's existing reviewed ownership procedure, not a new owner or the ASPIRE socket.
2. Select the **verified profile arm corresponding to physical right**. The mapping is a live check, not a prompt assumption; the terminal labels are profile names. Paste the shared prompt into a fresh session once the owner, arm mapping, and images are verified.
3. At the requested pause, verify stationary powered hold and grip. In the same supervisor terminal, only the operator runs the applicable `select-left` or `select-right` for **physical left**. Before motion resumes, take a new observation and confirm the switched active profile arm and continued right-arm hold. If any condition is missing, stop without moving.

## Choose the condition

- **Zero-shot:** paste only the shared prompt into a fresh session.
- **Simulation-skill transfer:** paste the shared prompt with the following first sentence: “Before moving, read `l2-01-sim-uncap-skill-v1.md` and use it as guidance, not a trajectory. Do not read prior real-robot task guides or run logs.” The [frozen simulation skill](../skills/arx-r5-tabletop-tasks/references/l2-01-sim-uncap-skill-v1.md) is the only additional task guidance. Do not show the rollout video to the policy in either condition.

## Shared prompt

> Run one attended L2-01 trial: the physical right arm picks up the black capped marker, then the physical left arm grasps the cap and removes it along the marker's axis. Start with both grippers empty and the capped marker on the agreed support. Use an intact, normally seated cap: no manual pre-loosening, pre-grasp, prepositioning in the grippers, or object adjustment during the run. Preserve the initial setup record.
>
> Before motion, confirm the reviewed host, current physical arm-to-channel mapping, correctly identified left and right wrist views, and three fresh RGB feeds. Keep the on-site operator present and all existing protections enabled. For task decisions use only fresh RGB, measured robot and gripper feedback, and current action receipts. Do not use depth, camera calibration, pixel-to-3D, stored poses or trajectories, earlier real-robot task guides, or earlier run logs.
>
> With only the physical right arm active, independently pick up the whole capped marker by its body. Confirm in fresh views that it cleared its support, the cap remains seated, and the marker is secure in the right gripper. Pause here. The operator may switch the active arm only after verifying both arms are stationary in powered hold, the right grasp remains stable, and the current mapping is correct. The right arm must keep its pose and grip; the switch must not move a robot or object. After the operator confirms, take fresh views before sending a left-arm action. Never issue a simultaneous two-arm command. Use one reviewed action and its receipt at a time. Limit the trial to 90 action requests, including rejected requests, or any stricter existing station limit.
>
> With only the physical left arm active, grasp the exposed cap and pull along the marker axis as observed in the current views. Keep the right arm holding the body. If a grasp slips, a view becomes stale, or clearance, host state, or tool outcome is uncertain, pause and re-observe; do not override a limit or retry an unknown outcome. On a safety fault, stop and report it to the operator. If a reviewed switch or stationary right-arm hold cannot be maintained, stop and record the blocker.
>
> Score success only when fresh views show the cap fully separated and independently held in the left gripper while the marker body is still held in the right gripper. A partial gap, a cap that moves with the body, or a dropped cap is not a pass. Record the approved arm switch separately from object intervention. Manual assistance with the object does not count as autonomous success. Keep subsequent supervised cleanup separate from the task outcome.

## Logging and controls

- Per trial: success or failure, systematic failure stage, any technical interruption or manual object intervention, start and end timestamps, first fresh frame to verified separation (successes only), operator phase-switch interval, input/output tokens (cached input if reported), and model cost. Count switch time in end-to-end time but report it separately. Report billed cost if available; otherwise label the cost as an estimate and retain the applicable model rates and usage breakdown. Unknown values are not zero.
- Per condition: report successes over valid trials and the success rate; list technical interruptions separately with reasons. Fix the model, layout, starting gripper/marker state, phase-switch procedure, limits, and decision budget across conditions.

## Simulation evidence

[Three-view simulation replay](media/l2-01-rgb-system2-keyframe-replay.mp4) (edited recorded keyframes, not continuous or real-time footage). Native scorer: pass at decision 29, axial clearance **8.37 mm**, both pieces retained. **17 min 26 s** from the first usable RGB observation to the terminal receipt. This is a single simulation success, not a real-robot result.
