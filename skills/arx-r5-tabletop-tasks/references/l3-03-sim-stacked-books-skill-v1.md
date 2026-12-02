# L3-03 two-arm stacked-book push and turn from RGB

## Simulation evidence

- In the archived `system2_rate20_seed0_repeat1` simulation run, System 2 passed the native evaluator. Both books turned 364.4°, finished fully inside the destination, and remained supported. The run used rendered depth and pixel-to-world queries.
- An earlier ASPIRE run recorded 362.8° of common rotation and simultaneous pushing while maintaining both support conditions. It finished with 0/2 books fully inside the target rectangle.
- On 2026-12-02, ten fixed pure-RGB CaP variants produced **0/10 native successes**. Seven stopped when visual alignment motion was rejected and three stopped when an alignment motion timed out. In all ten, the books remained supported and the evaluator recorded no overlapping push, meaningful common rotation, or books inside the destination.
- In the fresh after-CaP System 2 run, two paired staging moves settled. The next plan was rejected before motion. The fourth paired request moved for one step before the controller reported `collision_blocked`. A fresh observation confirmed both arms held position and both books stayed stacked in the source. The controller stopped with the native assessment still in progress. This run ended in a protective stop before any push, with 0/2 books in the destination.

## Supervised operating procedure

- Use the overview to locate both rectangles, the stack's outside edges, and the available turning space. Check both wrist views for clearance to the table, book edges, other gripper, and camera housings. Check each approach separately in visible free space before requesting paired contact. Confirm the measured TCP and the completed receipt after each staging move.
- On a rejected plan or a timeout, inspect the receipt, measured arm state, and new RGB before choosing any further motion. If an action reports `collision_blocked` or its outcome is unknown, stop motion and ask the attending operator to review the state. A retry needs a newly reviewed approach with verified clearance for both arms.
- Use short, reviewed paired pushes. After each, compare the headings and overhang of both books and check that the stack remained flat. If only one book turns, the overhang grows, or contact starts to lift the lower book, stop that push and re-observe. Reposition in clear space before another paired contact.
- Track signed angular progress of both books and preserve a route to the destination throughout the turn. Once a full turn is visible, choose a final push that carries **both complete footprints** into the target. A turn alone or a corner crossing the rectangle is partial progress.

Use live RGB and the reviewed paired-motion receipts. Record overlapping push contact and final containment for evaluation. These steps remain a proposed hardware procedure based on partial simulation evidence.
