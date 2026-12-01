# L3-02 — supervised two-arm nut removal

**Development trial.** The [simulation skill](../skills/arx-r5-tabletop-tasks/references/l3-02-sim-nut-skill-v1.md) describes the observed pickup and nut-engagement bottleneck. The archived attempts did not demonstrate removal.

## Operator setup

Prepare the normally threaded hex nut and rod on the agreed support. Start with both grippers empty and the nut threaded on the rod. Confirm the thread direction and layout before recording. Follow the attended terminal and ownership setup in [L2-01](ASPIRE_L2_01_REAL_EVAL_PROMPT.md). Begin with the physical right arm selected. Only the on-site operator may switch to the physical left arm after verifying stationary powered hold and a stable right-arm grip. The single-arm MCP cannot switch sides for this trial.

For the transfer trial, prepend “Before moving, read `l3-02-sim-nut-skill-v1.md` and use it as qualitative guidance.” A zero-shot trial uses just the shared prompt. Keep both conditions on the same setup, model, budget and scoring. Keep earlier real-robot guides and logs out of both policy sessions.

## Shared prompt

> Run one supervised L3-02 trial. Use the physical right arm to pick up and hold the threaded rod steady. Use the physical left arm to unscrew the hex nut counterclockwise as viewed from the exposed thread end, until it comes off. Do not pre-loosen, pre-grasp or manually support either part.
>
> Before motion, verify three fresh RGB views, each arm's physical identity and feedback, and the reviewed host. Use one reviewed action and receipt at a time. Pause with the rod securely held so the operator can verify stationary hold and switch the active arm. Re-observe the right grip and the exposed nut before commanding the left arm. The right arm must keep its pose and grip. End the attempt if safe separation of the two arm paths or stationary hold cannot be maintained.
>
> Use only live RGB, robot and gripper feedback and action receipts. Use no depth, camera calibration, pixel-to-3D, saved targets or replay. Limit the trial to 120 requests including rejections, or the stricter host limit. Pause for a safety stop or an unknown outcome.
>
> Evaluate from fresh views. The right gripper should retain the rod and the left gripper should retain the fully detached nut. Log whether pickup, nut grip, relative rotation and removal were observed. Report the outcome, first-observation elapsed time, token usage, cost and any human intervention. Log the arm-switch time separately.
