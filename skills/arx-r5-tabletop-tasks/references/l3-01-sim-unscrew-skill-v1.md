# L3-01: Unscrew a fixed bottle cap — Simulation-Derived Development Skill v1

**Status: not a validated RGB-only policy.** The recent pure-RGB online
simulation did not remove the cap. Transfer these checks and recovery
observations, not simulation TCP targets, gripper values, timing, or motion
sequences. Real performance is unverified. Use the [attended L3-01 setup](../../../docs/ASPIRE_L3_01_REAL_EVAL_PROMPT.md).
Only the physical right arm may move; the left arm stays stationary.

1. **Check the support and views.** The upright bottle must already be held by
   a rigid fixture, not by the other arm or a person. Identify the skirt of
   the cap, the neck, and the fixture in fresh overview and wrist RGB. Check
   clearance for jaws, links, wrist camera, payload and cables from more than
   one view. The hardware host's IK preview cannot certify collision-free
   clearance. Use these views and measured TCP feedback; do not backproject
   pixels or reuse simulator coordinates.
2. **Grasp the skirt, not the lid face.** Approach with open pads where both
   sides are visible. Verify that the sides are between the gripping pads
   before closing; compare the fresh image and measured opening afterward.
   A narrow opening, one pad crossing the lid face, or a shifting cap is
   evidence against a secure grasp. After a plausible grip, test a small
   unscrewing turn. Continue only if fresh views and readback support the cap
   following while the bottle stays fixed. A motion receipt and wrist
   rotation alone say nothing about the cap's turn.
3. **Reset the wrist clear of the part.** When you need a new turning range,
   stop torque. Release only if the cap is still supported by the neck.
   Confirm the cap stays put, lift the open pads clear, retreat to visible
   open space, and only then rotate the empty wrist back. Re-estimate the
   exposed skirt from fresh views before regrasping. Do not rotate backward
   against the cap, touch the fixture during the reset, or carry over the
   last end-of-turn height.
4. **Replan once when the view or contact changes.** After a confirmed
   pre-execution rejection with no motion, re-observe and choose a genuinely
   different, visibly clear approach; do not replay the target. If the cap
   tilts or a view loses the rim, cross-check overview and wrist images.
   For a slip, stop turning and (only with confirmed support and clearance)
   withdraw and regrasp the exposed side. If a local correction still gives
   face contact or no verified following, stop rather than squeeze harder.
   On a fault or unknown execution outcome, stop new motion and involve the
   on-site operator without bypassing any host check.
5. **Verify separation before final lift.** After convincing unscrewing
   progress, use a small bounded axial test only when grip, clearance,
   and support are clear. If the cap does not follow, stop the lift instead
   of pulling harder. Continue only when it visibly clears the neck and
   stays held; verify 3–5 cm above the opening with the bottle fixed before
   supervised cleanup. Contact, apparent overlap, or a dropped cap is not
   success.

## Evidence and limits

| Simulation run, same L3-01 task and seed 0 | Native result | What it showed |
| --- | --- | --- |
| Earlier online System 2, RGB-D exposed | Pass, one development episode | Cap rotated about 314°, then cleared the opening by 31.33 mm. No explicit pixel-to-3-D call was logged; this is not a verified RGB-only run. |
| Pure-RGB fixed CaP, best observed developmental candidate | Fail | Cap rotated about 277°; the late grasp slipped before removal. |
| Pure-RGB online System 2, 2026-11-30 | Fail, 0/1 | A rejected approach was recovered. A late slip was followed by regrasp and about 27° more rotation, but grip was lost again. Peak cap rotation was about 251°; no detachment in 50 native decisions before the 90-minute limit. The live chat chose the actions; this was not a pinned CLI model/effort run. |

These single-layout observations do not isolate the effect of depth or
establish a success rate for transfer. No real-robot result is claimed.
