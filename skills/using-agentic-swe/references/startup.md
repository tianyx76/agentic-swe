# 启动与红灯决策（速查）

**权威列表在 `SKILL.md`「启动检查」**；本表只补边缘情境，勿复制改写成第二套规则。

| 观察 | 动作 | 禁止 |
|---|---|---|
| 红灯 / `in-progress` 与 `active_id` 不一致 | 见 SKILL 启动检查第 2–4 步 | （同上） |
| 会话启动 | 轻量基线（测试/smoke），非默认全量重扫 | 每次开工硬跑过重「完整验证」 |
| L1（按后果判定，非文件数）且用户确认 | 直接改 + 相关验证 | 无确认时擅自跳过 spec；仅因“文件少”就降档 |
| 绿灯 + 有批准的 `plan.md` | `execute` | 跳过约定测试直接写实现；用 execute 代替 review |
| 开 PR / 做完了吗 / 能不能合并 | `review` | 实现者自批后标 `done` |
| 无 `AGENTS.md` | `init` | 直接改业务代码 |
| 外等 / 冲突暂停 | 可标 `blocked`，保证至多一个 `in-progress` | 并行开第二个活功能 |
| 用户显式要求交接 | 覆盖 `HANDOFF.md` + progress「当前交接」 | 默认收工自动写 HANDOFF |
| progress 交接为 active | 先读 `HANDOFF.md` 并核对 SHA | 忽略交接直接改范围外文件 |

收工时 `progress.md` 必须能回答：`active_id`、验证绿/红、下一步一句。
