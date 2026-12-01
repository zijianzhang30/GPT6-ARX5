# L1-03 supervised trial

2026-11-29, Asia/Shanghai. Checkout `real-robot-experiments` at `027a9b1`.

## Readiness

A read-only MCP client configured with `--task L1-03` returned the expected task, capability graph, and live overview, left-wrist, and right-wrist RGB. The physical left arm matched `left_wrist`, CAN channel `can1`, and feedback frame `left_base`. The on-site operator authorized motion after preflight. The physical right arm stayed in its hold position, with its wrist camera used for observation.

## Trial result

Four initial test lifts left the visor on the blue support. Motion paused at request 57. The operator asked to continue the same trial, and fresh RGB and robot feedback matched the paused scene before motion resumed.

The visor slid forward during the continued front-band approach, leaving its brim on the tabletop and its rear band over the blue support. A side-band grasp partially lifted the visor on request 83, then slipped on the next vertical lift. The revised pinch left the visor seated.

Motion paused again at request 100. At the operator’s request, the station was rechecked and the trial resumed with 20 requests remaining. Two approaches at the rear adjuster left the visor seated. The final request withdrew the empty gripper vertically. Full clearance was never verified, and the lowest upward peg remained free. The empty left arm ended in powered hold above the visor. The right arm and rack stayed in place.

- Action requests **120** total. The trial used 57 before the first pause, 43 before the second pause, and 20 after the final resumption. The total includes one host rejection at the observed-step limit. Requests 1 and 119 ended short of their pose targets with confirmed powered hold.
- Human intervention was limited to authorization. No safety stop or unknown motion outcome occurred.
- Time to a qualifying hang is unavailable. The last read-only check was 1784.6 seconds after the first usable observation.

| Observation | ID |
| --- | --- |
| First usable RGB | `1795941846381849269` |
| First test lift | `1795942065873010283` |
| Second test lift | `1795942144939806322` |
| Third test lift | `1795942428463391045` |
| Fourth test lift | `1795942550959713296` |
| Read-only RGB before the pause | `1795942564787969547` |
| Readiness on resumption | `1795942670544310448` |
| Visor slid forward | `1795942889042008352` |
| Partial lift | `1795943043894223033` |
| Slip from the gripper | `1795943058226048417` |
| Read-only RGB before the second pause | `1795943251338237580` |
| Readiness on final resumption | `1795943369584060039` |
| Final test lift | `1795943600650383780` |
| Empty gripper withdrawn at the request limit | `1795943623563388817` |
| Final read-only RGB | `1795943631021309577` |

## Recordings

The recorder ended on SIGTERM and was restarted after a 23.2-second gap while the robot was stationary. The two pauses before continuation produced recording gaps of 88.1 and 98.5 seconds. No action requests were submitted during any gap. The first and last frames decoded in each of the 81 MP4 segments, and the segment frame counts matched the manifests. [First recording manifest](recording/manifest.json) · [Second recording manifest](recording-02/manifest.json) · [First continuation manifest](recording-03/manifest.json) · [Final continuation manifest](recording-04/manifest.json)
