# 统一 CAN 接线前提

## 当前工作台映射

| 物理机械臂 | CANable 序列号 | CAN 接口 | SDK 端口 | 腕部相机序列号 | ASPIRE 臂标识、基坐标系、腕部视图 |
| --- | --- | --- | --- | --- | --- |
| 左臂 | `208833765931` | `can1` | `8766` | `CV2C86100180` | `left`、`left_base`、`left_wrist` |
| 右臂 | `2088335E5931` | `can0` | `8765` | `CV2C8610015R` | `right`、`right_base`、`right_wrist` |

每次实机任务先用 `/dev/serial/by-id/` 和现有 `slcand` 参数核对适配器与 CAN 接口，再对照实时反馈、腕部 RGB 图像和受监督控制宿主。以设备序列号识别适配器，`ttyACM*` 编号可能随插拔变化。发现任何不一致时，暂停动作并核实现场身份。

## 2026-11-29 更正说明

用户确认 2026-10-11 的物理左右接线表已经过时。本次按当前工作台的公开臂标识更正文档，并用运行中的 CAN 桥接和 SDK 服务核对了表中的设备序列号、接口、端口和相机配对。公开臂标识见 [workbench_arms.py](../../../workbench_arms.py)，基坐标系与腕部视图见 [aspire_review.py](../../../aspire_review.py)。

历史复核配置的 `left` 对应 `can0`，`right` 对应 `can1`。ASPIRE 会把这些内部配置键转换为上表的公开臂标识。旧实验记录中的物理左右描述以各自日期为准。

仓库中的 `tools/restore_can.sh`、`tools/rebuild_left_can_bridge.py` 和 `tools/restart_left_can_bridge.py` 固定操作 `can0` 及适配器 `2088335E5931`，即当前物理右臂。恢复前按实际目标通道核对脚本及 [共用流程](common-execution.md#每次启动的通信前置检查) 的恢复条件。
