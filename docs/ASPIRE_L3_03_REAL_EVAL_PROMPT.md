# L3-03 — supervised paired push and turn of two stacked books

**Paired-motion prerequisite.** The current ASPIRE MCP has one active arm. It can provide read-only views, but it cannot run the paired push below. The repository's [paired host](../supervised_dual_policy.py) uses [near-concurrent execution](../r5_dual_policy.py). Before scoring a trial, the operator must verify that the chosen attended paired controller can review both paths, command both physical arms in one request, and return usable per-arm receipts. Use recorded views to verify overlapping push contact. Until then, run observation and layout checks only.

## Operator setup

Reproduce the two rectangles, stack and table support. Start with both books fully inside the source, visibly stacked and free of either gripper. Record sufficient overview coverage to follow both book edges, accumulated angle and destination containment. Confirm physical-side routing from live feedback and keep both wrists visible. The simulation evidence includes an earlier full turn without final containment, 0/10 successes in pure-RGB CaP, and a subsequent System 2 protective stop during staging. Start with reviewed free-space staging and verify both gripper paths before any paired contact. [Simulation skill](../skills/arx-r5-tabletop-tasks/references/l3-03-sim-stacked-books-skill-v1.md)

For the transfer trial, prepend “Before moving, read `l3-03-sim-stacked-books-skill-v1.md` and use it as qualitative guidance.” A zero-shot trial uses just the shared prompt. Keep both conditions on the same setup, model, paired controller, budget and scoring. Keep earlier real-robot guides and logs out of both policy sessions.

## Shared prompt

> Run one supervised L3-03 trial. Use both grippers to push the two stacked books from the source rectangle fully into the destination rectangle, rotating the stack one full turn on the way. Both arms must contribute to an overlapping push. The books must stay stacked on the table throughout. Do not grasp or lift them.
>
> Start from fresh overview and wrist RGB, verified physical arm routing and current robot feedback. Confirm an attended paired-motion tool and receipts for both arms. If only single-arm tools are available, report the capability gap and stop before moving. Use one reviewed request at a time with clear paths for both grippers and wrists. Re-observe after each receipt. Pause for a safety stop or an unknown outcome.
>
> Use only live RGB, robot and gripper feedback and action receipts. Use no depth, camera calibration, pixel-to-3D, saved targets or replay. Limit the trial to 150 requests including rejections, or the stricter host limit.
>
> Use the recording to confirm overlapping push contact and a full signed turn for both books. After withdrawing the grippers, verify both complete footprints inside the destination and that the stack stayed supported throughout. Report any unobservable criterion as unconfirmed, and record the outcome, first-observation elapsed time, token usage, cost and human intervention.
