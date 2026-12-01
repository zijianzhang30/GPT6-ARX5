# Supervised L1-03 trial

2026-11-29, Asia/Shanghai. Checkout `real-robot-experiments` at `027a9b1`.

The read-only MCP client used `--task L1-03`. The task, capability graph and observations agreed on the physical left arm, `can1`, `left_base` and `left_wrist`. All three RGB streams advanced. The on-site operator authorized left-arm motion after preflight. The physical right arm stayed in hold. Its observed joint readings varied by at most 0.022 degrees and its gripper command stayed constant.

## Outcome

The lowest upward peg passed through the visor’s head opening and carried the visor after the left gripper opened and withdrew. The lower wrist angle showed clearance between the brim and rack feet. The overview showed clearance from the table and blue support. Fresh images showed the same position 9.0 seconds after all clearance checks passed.

| Milestone | Observation ID |
| --- | --- |
| First usable RGB | `1795944172764017103` |
| Full lift clear of the blue support | `1795944539904848620` |
| Release onto the peg | `1795945056939369039` |
| First post-withdrawal hanging frame | `1795945075419133993` |
| Full clearance verified | `1795945318709342452` |
| Fresh stability recheck | `1795945327687098045` |

The first post-withdrawal frame was captured 15 min 02.7 s after the first usable observation. The brim overlapped a rack foot in that view. The lower wrist angle first verified all clearance criteria at 19 min 05.9 s.

## Action requests and supervision

The trial used 69 action requests, including motions to verify clearance. The supervisor returned 62 completed receipts, six pre-execution rejections and one `correction_required` receipt. Rejections covered one opening request above the live gripper bound, two trajectory envelope checks, two joint tracking reserve checks and one inverse kinematics check. The correction receipt reported `position_not_reached` and a stationary hold. A fresh observation confirmed the hold before the next decision. The operator authorized motion. No hands-on intervention or emergency or latched safety stop occurred.

## Per-trial metrics

- **Success rate** — 1 successful trial out of 1 valid trial (100%).
- **Wall-clock time to confirmed result** — 19 min 14.9 s from the first usable observation at 17:22:52.764 to the required fresh stability recheck at 17:42:07.687, Asia/Shanghai. This includes the operator authorization wait.
- **Input** — 14,234,306 tokens. **Output** — 36,058 tokens, including 19,252 reasoning tokens. Counts are from the Codex usage records for all 112 model responses in the original trial turn, including setup and reporting.

The USD estimate uses the published GPT-6.2 Sol Standard rates. The cache-write row uses the 30-minute API rate for reference. The recorded cache-write count is zero. [Codex Standard rate card](https://help.openai.com/en/articles/20001415-chatgpt-rate-card-enterprise-token-based-pricing), [OpenAI API pricing](https://developers.openai.com/api/docs/models/gpt-6.2-sol)

| Token category | Tokens | USD per 1M tokens | Estimated USD |
| --- | ---: | ---: | ---: |
| Ordinary input | 279,746 | $2.00 | $0.559492 |
| Cache hit | 13,954,560 | $0.10 | $1.395456 |
| Cache write | 0 | $2.50 | $0.000000 |
| Output | 36,058 | $10.00 | $0.360580 |
| **Total** | **14,270,364** | | **$2.315528** |

## Evidence

- [First post-withdrawal overview](/home/ubuntu24/Documents/Codex/2026-11-24/new-chat-2/work/GPT6-ARX5/analysis/aspire_motion_20261129_171820/review/1795945075419133993_top.jpg)
- [Peg passage from the physical left wrist](/home/ubuntu24/Documents/Codex/2026-11-24/new-chat-2/work/GPT6-ARX5/analysis/aspire_motion_20261129_171820/review/1795945075419133993_right.jpg)
- [Brim clearance from the physical left wrist](/home/ubuntu24/Documents/Codex/2026-11-24/new-chat-2/work/GPT6-ARX5/analysis/aspire_motion_20261129_171820/review/1795945318709342452_right.jpg)
- [Stability recheck overview](/home/ubuntu24/Documents/Codex/2026-11-24/new-chat-2/work/GPT6-ARX5/analysis/aspire_motion_20261129_171820/review/1795945327687098045_top.jpg) and [physical left wrist](/home/ubuntu24/Documents/Codex/2026-11-24/new-chat-2/work/GPT6-ARX5/analysis/aspire_motion_20261129_171820/review/1795945327687098045_right.jpg)
- [Trial recording manifest](/home/ubuntu24/Documents/Codex/2026-11-24/new-chat-2/work/GPT6-ARX5/analysis/l1-03-supervised-r4XsSLQG/recording_02/manifest.json)

An initial recorder ended before the first action. The restarted recorder covered all action requests through the stability check. The first and last frames decoded in all 54 trial MP4 segments. The recorder marked 40 missing slots and 24 duplicate slots across the three streams.
