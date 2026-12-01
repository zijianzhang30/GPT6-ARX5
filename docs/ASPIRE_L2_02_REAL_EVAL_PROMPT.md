# L2-02 — supervised middle-book extraction

**Development trial.** The archived pure-RGB simulation did not complete the task. The [simulation skill](../skills/arx-r5-tabletop-tasks/references/l2-02-sim-book-skill-v1.md) records its support and engagement bottlenecks.

## Operator setup

Match the simulation's three-book stack and support. Mark or record the starting middle edge and retain a scale for judging 50 mm of outward travel. Start with no book held. Follow the attended terminal and ownership setup in [L2-01](ASPIRE_L2_01_REAL_EVAL_PROMPT.md). The selected physical arm starts on the right. The operator may switch to the left only after confirming a stable right-arm hold and both arms stationary. The single-arm MCP cannot switch sides for this trial.

For the transfer trial, prepend “Before moving, read `l2-02-sim-book-skill-v1.md` and use it as qualitative guidance.” A zero-shot trial uses just the shared prompt. Keep both conditions on the same setup, model, budget and scoring. Keep earlier real-robot guides and logs out of both policy sessions.

## Shared prompt

> Run one supervised L2-02 trial. Use the physical right arm to hold the top book steady and the physical left arm to pull the middle book outward 5 cm. The lower book must stay on its original support. Keep the middle book supported and held at the qualifying displacement. Do not fully remove it, release it early or manually reposition the stack.
>
> Start with fresh overview and wrist RGB views, identified physical arms, robot feedback and an on-site operator. Move only the selected arm. Once the top book is held, pause for the operator to verify stationary hold and select the physical left arm. Re-observe both hands and the stack before pulling. Stop if maintaining support requires concurrent movement that this host cannot provide.
>
> Choose each action from live RGB, robot and gripper feedback, and the previous receipt. Use one reviewed action at a time. Use at most 120 requests, including rejections, and honor stricter host limits. Use no depth, camera calibration, pixel-to-3D, saved targets or replay. Pause for any safety stop or unknown outcome.
>
> Verify travel with the initial and final views. A qualifying frame must show the middle book held and pulled 5 cm while the top book is steady and the lower book remains supported. Report the observed travel, support status, outcome, time from the first usable observation, token usage, cost and any human intervention. Log the arm-switch time separately.
