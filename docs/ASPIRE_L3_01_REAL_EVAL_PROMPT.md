# L3-01 — supervised real-robot evaluation

**Development transfer, not yet run on hardware.** The pure-RGB System 2
simulation did not complete the task. This trial tests whether its handling
and recovery observations help on the real station. Do not use it as a replay.

## Operator setup

1. On the current `real-robot-experiments` checkout, follow the
   [common execution procedure](../skills/arx-r5-tabletop-tasks/references/common-execution.md)
   and verify the single qualified review owner and
   [live wiring and camera identities](../skills/arx-r5-tabletop-tasks/references/can-mapping.md).
   Do not start a competing owner or replace a healthy holding process to
   install this change. Verify both arms are stationary, the work area and
   the fixed fixture are clear of the arm, wrist/camera, and cables, and the
   operator can stop motion. Use an intact, normally seated screw cap on an
   upright bottle secured in a bench-fastened fixture. No pre-loosening or
   human restraint. Frame the cap side wall, opening, fixture, and fingers.
   Save the initial state and start the three-view recording.
2. Use the existing attended `tools/held_policy_review.py` host workflow
   with **`--working-arm right`** and `--aspire-socket` at a private local
   socket. With `--aspire-socket` the flag takes the **physical** arm name.
   Set the stdio MCP command to `python3` and the arguments to the checkout's
   absolute path to `tools/aspire_system2_mcp.py`, `--socket`, the host's
   absolute socket path, and `--task L3-01`. Start the MCP client without
   `--allow-motion` for preflight.
3. After the checks and on-site authorization, enable motion only through
   the existing supervised procedure (`--aspire-allow-motion` on the host,
   `--allow-motion` on the client). If a safe supervised handoff is required,
   the operator handles it. Reload the MCP client configuration as needed;
   the policy does not enable or replace the host. Re-check right-arm
   selection and take fresh images and feedback after enablement. Do not
   change tracking, travel, gripper, observation-age, or speed limits.
   IK preview is not verified collision avoidance or force control on this
   hardware.

## Choose the condition

- **Zero-shot:** paste the shared prompt into a fresh session without the
  simulation reference.
- **Development-experience transfer:** prepend this sentence to the shared
  prompt: “Before moving, read `l3-01-sim-unscrew-skill-v1.md` in the
  repository. Use it as qualitative guidance, not as a trajectory to replay.”
  The [frozen reference](../skills/arx-r5-tabletop-tasks/references/l3-01-sim-unscrew-skill-v1.md)
  is the only additional task guidance. Do not give either condition prior
  real-robot bottle notes, experiment logs, or rollout videos.

## Shared prompt

> Run one supervised L3-01 trial on the current `real-robot-experiments` checkout with MCP option `--task L3-01`. Use the physical right arm to unscrew the normally seated cap from the fixed upright bottle and lift the separated cap 3–5 cm above the opening while retaining it. Keep the physical left arm stationary; use its wrist camera only as a passive view. Do not move the bottle body or fixture. Do not loosen the cap manually or have a person hold the bottle.
>
> First call `r5_task`, `get_capability_graph`, and `observe` in read-only mode. Verify L3-01, the physical right arm (`can0` on this station), its `right_wrist` view and `right_base` feedback, and all three fresh RGB views. If any check fails, report it and do not move. Wait for the on-site operator to authorize motion. After enablement, recheck that only right-arm motion is exposed and get a fresh observation.
>
> Use only the current RGB views, measured TCP and gripper feedback, and action receipts for execution. Do not use depth, camera calibration, pixel-to-3D, saved poses or trajectories, or earlier real-robot bottle guides or logs. Send one reviewed action at a time in `right_base` using the latest observation ID. Wait for its receipt and inspect new images before deciding again. Limit the run to 120 action requests including rejected ones; honor any stricter host limit. Pause on slip or uncertain clearance; stop and notify the operator on any safety fault, unknown outcome, or loss of supervision. Do not repeat a failed action blindly or change a protection.
>
> Count success only when fresh views verify that the cap is fully detached, still held in the right gripper, and 3–5 cm above the opening, with the bottle still fixed. If separation, retention, or distance is unclear, report it as unconfirmed. Record the first qualifying frame before supervised cleanup. Report the outcome, elapsed time from the first usable observation, number of action requests, and any intervention or safety stop.

## Record the trial

- Keep the prompt/condition, initial scene, three-view recordings, receipts,
  failure stage if applicable, and whether the fixture moved. Record any
  object assistance or technical interruption separately. Do not count manual
  help as an autonomous success.
- Log wall time and first usable frame to verified success (successes only),
  input/output tokens and cached input when reported, and actual billed cost
  or a clearly labeled estimate. Unknown values are not zero. If comparing
  conditions, hold layout, model, interface, safety limits, and budget fixed.
- An externally verified physical scale may be used for scoring after the
  motion stops. Do not feed calibration or a pixel-to-3D conversion to the
  policy. Score the endpoint before the operator's normal reviewed cleanup.
