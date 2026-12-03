# Changelog

## 2.2.0 — 2026-12-02

- **纪律**：`evidence` 改为 `[{cmd, result, date}, ...]`；启动检查 SSOT 在 `using-agentic-swe`；红灯只许 `debug`；review 不通过保持 `in-progress`
- **检测**：新增 `scripts/check_feature_list.py`，pytest 覆盖失败模式；CI 经 pytest 合入；`--with-verify` 的 `verify.py` 先跑纪律检查
- **触发**：收紧各技能 description（WHEN / 反例 / 中英触发词）；新增 eval case：`redlight-no-spec`、`review-trigger`、`continue-trigger`
- **参考**：`using` 的 startup/evidence；`execute`/`review` 的 antipatterns（无单独 memory.md）
- **文档**：README 明确范围与安全边界；模板 `AGENTS.md` 增加安全红线一行；evals 发版手跑清单
- **定位**：脚手架 + 工作流技能；不做模型运行时；记忆靠现有 progress/feature_list 文档
- **文案审查**：开 PR 只走 review；AGENTS 收尾不误清 `active_id`；路由补 L1；plan/execute 允许标明无自动化测试；`blocked` vs 评审未过区分；init 升级 evidence；README/CLAUDE 入口补全

## 2.1.2

- 分层 init（core / claude / cursor / verify）；`feature_list.json` + 红灯规则初版
