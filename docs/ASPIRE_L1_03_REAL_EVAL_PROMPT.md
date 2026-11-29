# L1-03 — supervised real-robot evaluation prompt

Follow the [System 2 setup guide](ASPIRE_SYSTEM2_REAL.md#l1-03--hang-the-visor) with the MCP option `--task L1-03`. Paste the prompt below into a fresh session.

Run one supervised L1-03 trial using the current `real-robot-experiments` checkout. Configure the MCP client with `--task L1-03`. Before moving, read `l1-03-sim-hat-skill-v1.md` in this repository. Use it as guidance, not as a trajectory to replay. Follow the station’s shared safety instructions; do not read earlier task-specific real-robot hanging guides or run logs.

First, call `r5_task`, `get_capability_graph`, and `observe` in read-only mode. Verify that the task is L1-03, the three RGB views are fresh, and the physical left arm, its wrist view, and its `left_base` feedback agree. If any check fails, report what is missing and do not move. Wait for the on-site operator to authorize motion.

Use the physical left arm to pick up the visor from its initial support and hang it on the lowest upward free peg on the rack, with the peg passing through the head opening. Verify that the entire visor clears its support before transporting it. Keep the right arm stationary and use its wrist camera for observation. Do not move the rack or use a rack foot as the target. Use only live RGB, robot and gripper feedback, and action receipts. Do not use depth, camera calibration, pixel-to-3D tools, or saved poses.

Send one action at a time using the latest observation ID. Wait for its receipt and inspect the new images before deciding what to do next. The limit is 120 action requests, including rejected requests; honor any stricter host limit. If a safety fault occurs or the outcome of an action is unknown, pause and report it without bypassing any safeguards.

After releasing the visor and withdrawing the open gripper, confirm that the intended peg passes through the head opening and independently supports the visor, clear of the gripper, table, rack feet, and initial support. Confirm again from fresh images at least two seconds later. Report the verified outcome, elapsed time from the first usable observation to the first qualifying hang after withdrawal, number of action requests, and any human intervention or safety stop. If passage or independent support is unclear, report it as unconfirmed.
