# L2-06 — supervised jelly lift and return

The [simulation skill](../skills/arx-r5-tabletop-tasks/references/l2-06-sim-jelly-skill-v1.md) includes evidence from a pure-RGB System 2 development pass. The native scorer recorded 75.7 mm of held lift and successful return to the original box. The run used 26 action decisions and took 22 min 29 s from the first usable view to native success. The exact model effort was not independently verified. This protocol remains pending on hardware.

## Operator setup

Use a comparable exposed jelly segment on the same kind of green support box, with enough clearance around it for the left gripper. Save the initial scene and record all three views. Follow the [ASPIRE System 2 setup](ASPIRE_SYSTEM2_REAL.md) with one attended review host, the physical left working arm and the corresponding private socket. Add `--task L2-06` to the MCP stdio arguments. In read-only mode confirm the task, `left_base`, the matching wrist view and the stationary right arm before the on-site operator enables motion. Check that the recording can establish the 5–20 cm lift relative to the initial support.

For the transfer trial, prepend “Before moving, read `l2-06-sim-jelly-skill-v1.md` and use it as qualitative guidance.” A zero-shot trial uses just the shared prompt. Keep both conditions on the same setup, model, budget and scoring. Keep earlier real-robot guides and logs out of both policy sessions.

## Shared prompt

> Run one supervised L2-06 trial. Use only the physical left arm to pick up the jelly from its green box, lift it 5–20 cm clear of the support, put it back on the same box and release it. Keep the physical right arm stationary and use its camera only for observation. Do not move the box.
>
> Call `r5_task`, `get_capability_graph` and `observe`. Verify the selected physical left arm and its `left_base` feedback and that all three RGB views are fresh. Wait for on-site authorization. Use the latest observation ID for each one-action request and inspect its receipt and new views before deciding again. Use only live RGB, robot and gripper feedback and action receipts. Use no depth, camera calibration, pixel-to-3D, saved targets or replay.
>
> Use at most 120 action requests, including rejections, and honor stricter host limits. Pause and report any safety stop or unknown outcome. After withdrawing, verify the recorded supported lift and that the released jelly rests on its original box. Report the lift range, outcome, first-observation elapsed time, token usage, cost and any human intervention.
