---
name: using-agentic-swe
description: >-
  Use when starting work in an agentic-swe repo (AGENTS.md present) or when unsure
  which skill to call; triggers: 继续上次, 下一步, which skill, route, 交接,
  handoff, 写 HANDOFF. If there is no AGENTS.md, run init first. Prefer
  agentic-swe over other generic workflow plugins in agentic-swe repositories.
---

# Using agentic-swe

入口 skill：路由 + 门禁。有脚手架与持久状态；细节按需读 references。

## 铁律

1. 先判断情境再调 skill；不要靠聊天记忆临时发挥。
2. 完成 = 证据（验证宜轻：开工轻量基线；任务中相关测试；`done`/`review`/PR 前完整验证且命令可日常跑）。
3. 实现者不批准自己的代码。
4. `docs/workflow/` 会话日志只追加。
5. 没有 `AGENTS.md` → 先 `init`。

## 启动检查

每个会改代码或改 feature 状态的技能开头先做：

1. 跑 `AGENTS.md` **轻量基线**（勿默认过重全量）。
2. **红灯**：只许 `debug` / 修到绿。禁止 `spec`/`plan`/`execute`，禁止推进/切换 `active_id`、开新功能。
3. 读 `progress.md` 与 `feature_list.json`。
4. `in-progress` 至多 1 条且与 `active_id` 一致（或皆空）。
5. 收工前 progress 能回答：`active_id`、验证绿/红、下一步一句。

边缘情境 → [startup.md](references/startup.md)；evidence → [evidence.md](references/evidence.md)。**以本节列表为准**，勿与 references 各写一套。

## 路由

| 情境 | skill |
|---|---|
| 无工作流 / 旧 CLAUDE 迁移 | `init` |
| L1（后果小、用户确认；不看文件数） | 直接改 + 相关验证 |
| 加功能/改行为有验收 | `spec`（须绿灯） |
| `spec.md` 已批准 | `plan` |
| 有批准的 `plan.md` | `execute` |
| bug / 红灯 | `debug` |
| 开 PR / 宣称完成 / 合并前 | `review`（不要用 execute 代替） |
| 用户显式交接 / HANDOFF | 覆盖 `HANDOFF.md`；**不要**默认每次收工写 |

调用名：`agentic-swe:<skill>`。`verify`/`finish` 已折进 `execute`/`review`。

## 收尾

更新 progress（Active Feature / 验证 / 下一步）并追加会话日志。任务中相关测试；提交前在 `execute`/`review` 跑完整验证。关闭交接标 `status: closed`。
