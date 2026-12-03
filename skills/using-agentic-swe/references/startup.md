# 启动与红灯决策

在改代码或改 `feature_list` 之前走完下表。细则以 `SKILL.md`「启动检查」为准。

| 观察 | 动作 | 禁止 |
|---|---|---|
| 完整验证失败（红灯） | 只 `debug` / 修到绿 | `spec` / `plan` / `execute`；切 `active_id`；开新功能 |
| `in-progress` > 1 或与 `active_id` 不一致 | 先对齐；外等可标 `blocked` | 并行开第二个活功能 |
| L1 且用户确认 | 直接改 + 验证 | 无确认时擅自跳过 spec |
| 绿灯 + 有批准的 `plan.md` | `execute` | 跳过约定测试直接写实现；用 execute 代替 review |
| 开 PR / 做完了吗 / 能不能合并 | `review` | 实现者自批后标 `done` |
| 无 `AGENTS.md` | `init` | 直接改业务代码 |

收工时 `progress.md` 必须能回答：`active_id`、验证绿/红、下一步一句。
