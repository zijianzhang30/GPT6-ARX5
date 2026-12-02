# PyRUA-Lean 真机试跑

入口使用仿真同款 PyRUA-Lean `ArmToolkit` 的 `cells` 模式和持久 Python 命名空间。GPT 从任务指令、三路首帧和实测状态开始，在线编写 Cell。每个 Cell 可以组合多次操作并根据反馈分支。试验入口只加载任务指令和公开 API，不加载 GPT-Policy、任务 Skill 或历史动作。默认使用 Codex，也支持仿真版的 OpenAI 兼容运行方式。

真机适配现有 `held_policy_review.py` 的 v2 Unix socket。原宿主继续负责 IK、运动检查、执行与保持。一次回合使用宿主选定的一只物理臂，两只臂的状态和三路 RGB 都可观察。坐标以工作臂基座为原点，单位为米，四元数为 WXYZ。当前宿主只提供 RGB 和机器人反馈，依赖仿真 RGB-D 或 `world_map` 的 Cell 需要另行适配。真机任务由独立观察者依据视频和现场结果验收。

## 部署与只读预检

在真机站用 Python 3.10 或更新版本建立独立虚拟环境。准备监督宿主和三路 MP4 录像时遵循站点的[共用执行流程](../skills/arx-r5-tabletop-tasks/references/common-execution.md)。沿用同一会话用户拥有的既有 socket，将路径设为 `ARX_REVIEW_SOCKET`。示例沿用仓库 L3-04 的三块布局，工作臂为物理左臂。

```bash
git fetch origin experiments/real-pyrua-lean
git switch -c experiments/real-pyrua-lean FETCH_HEAD
python3 -m venv .venv-pyrualean
.venv-pyrualean/bin/python -m pip install -r requirements-pyrualean.txt
.venv-pyrualean/bin/python -m tools.run_real_pyrualean \
  --socket "${ARX_REVIEW_SOCKET:?set to the active v2 review socket}" \
  --task L3-04 --arm left --preflight --output analysis/pyrualean-l3-04-preflight
```

预检只请求宿主能力和一组观测。从输出目录打开 `initial/` 的三个画面，核对实物、视角、工作臂和宿主状态。真实执行需使用现场已启用动作的宿主，并在客户端传入 `--enable-motion`。

## 单轮试跑

对照实验应将模型、推理档位、任务物品数量、初态、预算和评分口径提前登记。以下预算是示例，正式对比时使用已登记的数值。`PYRUA_PILOT_MODEL` 填仿真对应配置的模型 ID。需要自定义 Codex 服务时，提供 `--base-url` 和 `--api-key-env`，后者接收环境变量的名字。使用 OpenAI Chat Completions 服务时另加 `--runtime openai`，并提供服务的 API 基地址。

```bash
.venv-pyrualean/bin/python -m tools.run_real_pyrualean \
  --socket "${ARX_REVIEW_SOCKET:?set to the active v2 review socket}" \
  --task L3-04 --arm left --enable-motion \
  --model "${PYRUA_PILOT_MODEL:?set to the registered model ID}" --reasoning medium \
  --budget-s 600 --max-cells 30 --max-actions 40 \
  --output analysis/pyrualean-l3-04-run01
```

每轮写入新目录。启动时记录预检、任务提示和首帧。运行时保留生成的 Cell、动作回执摘要、模型事件与最后一组已确认的画面。遇到规划拒绝后需要重新观测。遇到故障保持或无法确认动作结果时，客户端锁住后续动作，现场人员通过既有宿主核对状态。

## 结果

- `result.json` 记录总耗时、提交动作数、模型报告和可用的 Token。OpenAI 运行方式记录包含重试的请求数。Codex 自带事件流缺少精确 HTTP 请求数，对应字段留空。
- `actions.jsonl` 区分提交后的拒绝、需要修正、完成和未知结果。完成回执表示宿主确认机器人动作结束。物体是否进展从视频独立核对。
- `independent_task_success` 初始为空。L3-04 按本轮已登记的标准独立确认自主拾刷及刷子撤开后所有登记方块均留在簸箕内部，记录人工干预与实际入箕数。

本地验证使用模拟监督宿主和模拟模型回包。部署后由现场人员负责设备预检和物理验收。
