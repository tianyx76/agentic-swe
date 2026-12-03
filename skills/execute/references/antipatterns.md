# Execute 反例

| 反例 | 正确做法 |
|---|---|
| 红灯仍开新任务 / 切 `active_id` | 先 `debug` 修到绿 |
| 两个 feature 同时 `in-progress` | 先收尾或 `blocked`，一次一个 |
| 先写实现再补测试 | 先失败测试，再最小实现 |
| 改断言让测试变绿 | 修实现或重开讨论 |
| 勾选 plan 却不跑任务验证 | 每任务跑通再勾、再提交 |
| 全部勾完就标 `done` / 用 execute 开 PR | 只写 `evidence` 草稿，交给 `review` |
| 无测试任务硬造空测试 | 尊重 plan 的「无自动化测试」说明 |
| 只改实现、不改测试/文档/配套 | 同一变更交付面改齐（与语言无关） |
| 聊天里记进度，不改 progress / feature_list | 同步 Active Feature、验证结果、下一步 |
| 计划不对就偷偷改范围 | 先写 `Ruling: …`，再改 plan 或停下来问 |
