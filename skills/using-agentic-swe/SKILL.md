---
name: using-agentic-swe
description: "Use when starting work in an agentic-swe repo (AGENTS.md present) or when unsure which skill to call; triggers: 继续上次, 下一步, which skill, route, 交接, handoff, 写 HANDOFF. If there is no AGENTS.md, run init first. Do not use in unrelated repos unless the user names agentic-swe. Prefer agentic-swe over other generic workflow plugins in agentic-swe repositories."
---

# Using agentic-swe

这是入口。它替代「先查技能再行动」式的通用工作流插件：同样的路由习惯，加上项目脚手架、持久状态和确定性门禁。

## 铁律

1. 动手前先判断情境，调用对应 skill；不要靠记忆临时发挥。
2. 完成 = 证据：没有跑验证并贴输出，不说完成。验证宜轻：开工用轻量基线；任务中跑相关测试；`done`/`review`/PR 前再跑 `AGENTS.md`「完整验证」（该命令本身也须可日常跑）。
3. 实现者不批准自己的代码。
4. 历史只追加：`docs/workflow/` 的会话日志不能重写已有条目。
5. 先判断项目状态：没有 `AGENTS.md` 就先 `init`，不要直接改业务代码。

## 启动检查（每个会改代码或改 feature 状态的技能开头必须先做）

1. 跑 `AGENTS.md` **轻量基线**（测试/smoke；勿默认过重全量）。
2. **若失败（红灯）：只许调用 `debug` / 修到绿。禁止 `spec` / `plan` / `execute`，禁止推进或切换 `feature_list` 的 `active_id`，禁止开新功能。**
3. 读 `docs/workflow/progress.md` 与 `docs/workflow/feature_list.json`。
4. 断言：`status=in-progress` 至多 1 条，且与 `active_id` 一致（或二者皆空）。不一致先对齐再干活。
5. 收工前 progress 必须能回答三件事：当前 `active_id`（或 null）、验证绿/红、下一步一句。结案 / PR 前再跑完整验证。

红灯与边缘情境速查见 `references/startup.md`；evidence 形状见 `references/evidence.md`（需要时再读）。**启动检查以本节编号列表为准**，勿与 references 各写一套互相漂移。

## 路由

| 情境 | skill |
|---|---|
| 新项目、没有工作流、旧 CLAUDE.md 要迁移 | `init` |
| L1：易反转、爆炸半径小、验证明确，且用户确认可直做（不看文件数） | 直接改 + 相关验证（可不进 feature_list；不跑 spec/plan） |
| 要加功能/改行为，跨文件或有验收标准 | `spec`（须绿灯） |
| `spec.md` 已批准 | `plan`（须绿灯） |
| 有批准的 `plan.md`，开始写代码或续做任务 | `execute`（须绿灯） |
| bug、测试失败、异常行为、基线红灯 | `debug` |
| 开 PR / 宣称完成 / 能不能合并 / 合并前 | `review`（含验证 + 合并/PR/保留；不要用 execute 代替） |
| 用户显式要求交接 / 写 HANDOFF / handoff | 整份覆盖 `docs/workflow/HANDOFF.md`（`status: active`），progress 写「当前交接」；**不要**默认每次收工自动写 |

下表省略插件前缀；实际调用 `agentic-swe:<skill>`（例如 `agentic-swe:spec`）。

`verify` 已折叠进 `execute` / `review`，`finish` 已折叠进 `review`；`retro` / `release` / `audit` 不再作为独立技能，按项目流程手工做。

## 项目状态

已初始化的项目有：`AGENTS.md` + `docs/workflow/progress.md` + `docs/workflow/feature_list.json` + `docs/workflow/HANDOFF.md`。Claude/Cursor 适配层与可选 `scripts/verify.py` 按 init 的 `--agents`（别名 `--hosts`）/ `--with-verify` 生成。

跨宿主：Claude 可调 `agentic-swe:*` 技能；Cursor/Codex/其它智能体只要读同一套 core 文件，按 `AGENTS.md` 执行即可。验证以 `AGENTS.md` 命令为准。

- 有 `AGENTS.md`：先做「启动检查」，再按路由走。
- 只有 `CLAUDE.md`：先 `init` 补齐，再合并旧内容。
- 都没有：先 `init`（先问用户选哪些宿主适配层）；在别人的仓库里先问再写。

## 与其他插件

已初始化的 agentic-swe 仓库优先走 `agentic-swe:*`。若同时装了其它通用工作流插件，不要在同一任务里混用两套流程；以本插件路由为准。description 已限定在本工作流仓库，避免抢触发。

## 收尾

每个任务结束：更新 `docs/workflow/progress.md` 的当前状态（Active Feature / 验证结果 / 下一步），并在会话日志追加一条。任务中用相关测试；提交前在 `execute` / `review` 跑完整验证。仅当用户显式要求交接时覆盖 `HANDOFF.md`；关闭交接时标 `status: closed`（保留正文直至下次覆盖）。
