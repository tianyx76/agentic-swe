# Review 反例

| 反例 | 正确做法 |
|---|---|
| 实现者独自宣布可以合并 | 换上下文 / 子 agent 评审 |
| `evidence` 为 `[]` 仍标 `done` | 先补 `{cmd, result, date}` |
| plan 未勾完标 `done` | 退回 `execute` |
| 评审不通过却 `active_id=null` | 保持 `in-progress`，progress 记阻塞 |
| 口头「测过了」无输出 | 重跑完整验证并贴结果 |
| 把 Suggestion 当合并阻塞堆一堆 | Critical/Important 必须修；Suggestion ≤ 5 |
| 混入无关重构却称符合 spec | 范围轮次打回或拆 PR |
