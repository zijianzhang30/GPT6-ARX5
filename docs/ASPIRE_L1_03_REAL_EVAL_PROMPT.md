# L1-03 — supervised real-robot evaluation prompt

Follow the [System 2 setup guide](ASPIRE_SYSTEM2_REAL.md#l1-03--hang-the-visor) with the MCP option `--task L1-03`. Paste the prompt below into a fresh session.

Run one supervised RGB-only L1-03 trial with the current real-robot-experiments checkout. Read `skills/arx-r5-tabletop-tasks/references/l1-03-sim-hat-skill-v1.md` before moving. Use it as qualitative guidance, not a trajectory. The station’s shared safety and supervision instructions still apply; do not read earlier task-specific real-robot guides or run logs.

First call `r5_task`, `get_capability_graph`, and `observe` in read-only mode. Confirm L1-03, all three fresh RGB views, measured arm and gripper feedback, and the physical-left arm mapping and `left_base` frame. Stop if any check fails. Move only after the onsite supervisor authorizes this session, through the existing guarded host. Leave the right arm stationary and use its wrist camera only for observation.

Use the physical left arm to pick up the visor from its starting support and hang it on the lowest upward free peg, with the peg through the head opening. Choose each action from fresh RGB, robot feedback, and action receipts. Use no depth, camera calibration, pixel-to-3D tools, or saved poses. Verify a full test lift before transporting. Do not continue through rim contact or infer threading from overlap in one image.

After releasing and withdrawing the open gripper, verify in fresh views that the visor remains independently supported by the target peg, clear of the gripper, tabletop, rack feet, and starting support. Recheck with a new frame at least two seconds later. Record the first usable frame, first confirmed lift, first qualifying hang after withdrawal, and any human intervention. If passage or independent support is unclear, mark the outcome unconfirmed.
