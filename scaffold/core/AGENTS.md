# {{PROJECT_NAME}}

{{PROJECT_NAME}} 的 agent 共用说明（人看 `README.md`）。

## 命令

- 安装依赖：{{INSTALL_CMD}}
- 测试：{{TEST_CMD}}
- Lint：{{LINT_CMD}}
- 类型检查：{{TYPECHECK_CMD}}
- 完整验证：{{VERIFY_CMD}}

> **验证真相源就是本段命令**。空项请按项目手工补全。可选的 `scripts/verify.py` 只是增强，不能替代本文件。
>
> **验证宜轻**：开工前与任务中的检查都不要过重；「完整验证」本身也应配成可日常跑（秒～分钟级），禁止默认整仓重扫拖垮节奏。重量跟档位与爆炸半径匹配。

## 启动

写代码前：

1. `pwd` 确认工作目录
2. 读完本文件
3. 跑**轻量基线**（优先「测试」或项目约定的 smoke；仅当其已足够轻时才用「完整验证」）
4. **若失败：只许修到绿**——禁止推进/切换 `docs/workflow/feature_list.json` 的 `active_id`，禁止开新功能
5. 读 `docs/workflow/progress.md` 与 `docs/workflow/feature_list.json`
6. 若 progress「当前交接」为 **active**：读 `docs/workflow/HANDOFF.md` → 核对分支/SHA → 复现**一条**相关验证（不必全量）→ 用自己的话复述「下一步」→ 再改
7. 需要时读项目文档（README / docs）；`git log --oneline -5`

## 工作规则

- **功能真相源**：`docs/workflow/feature_list.json`（做什么、状态、证据）
- **实施步骤**：当前功能的 `plan.md`（怎么做）；二者勿混用
- **进度板**：`docs/workflow/progress.md`（项目状态 + 只追加会话日志）
- **任务接力**：`docs/workflow/HANDOFF.md`（一次中断任务的快照；**仅用户显式要求交接时整份覆盖**；默认收工只更新 progress，不自动写 HANDOFF）
- **一次一个**：同时只允许一个 `active_id` / `in-progress`
- **验证分层**：任务中优先跑与改动相关的测试/命令；标 `done` / `review` / 开 PR 前再跑「完整验证」并留输出
- **同一变更交付面**：行为变了，须在同一轮改齐实现、测试、注释、文档，以及受影响的配置 / CI / 模板 / 示例 / 评测；禁止只改实现源文件留下漂移（与语言无关）
- **不越界**：不改与当前 feature 无关的文件
- **可续跑**：收工后下次能直接跑轻量基线

## 完成定义

功能标 `done` 当且仅当：

- [ ] 行为已实现，对应 `plan.md` 勾完
- [ ] 相关测试已新增或更新，并与行为一致（任务中已用相关命令验证过）
- [ ] 注释、文档（含 README / 技能或操作说明，若受影响）与实现同真源；过时说明已删或改
- [ ] 受影响的配置、CI、模板、脚本、示例命令、评测用例（若有）已对齐
- [ ] 「完整验证」已实跑（须保持可日常跑；过重则先改命令再标完成）
- [ ] `feature_list` 该项 `evidence` 为非空数组，每项含 `cmd` / `result` / `date`
- [ ] `review` 通过

没有输出或 `evidence` 为空数组 `[]` 不算完成。只改实现、未改测试/文档/配套，不算完成。

`evidence` 示例：

```json
[{"cmd": "（本项目的测试/验证命令）", "result": "exit 0; 全部通过", "date": "YYYY-MM-DD"}]
```

## 收尾

1. 更新 `progress.md`（Active Feature、「验证结果」、下一步、当前交接指针；追加会话日志）
2. 同步 `feature_list.json`（status / evidence）
3. **`active_id`**：仅当功能已 `done`、或用户明确换功能时清空/切换；评审未过或仍在做 → **保持** `in-progress` 与当前 `active_id`
4. **交接（显式）**：仅当用户要求写 HANDOFF 时，整份覆盖 `docs/workflow/HANDOFF.md`（`status: active`），并在 progress 写上「当前交接」；关闭时标 `status: closed`（保留正文直至下次覆盖）。禁止把密钥写入 HANDOFF
5. 记录未解决阻塞；提交到安全状态

## 工作流

工作流：`spec` → `plan` → `execute` → `review`；异常用 `debug`。开 PR / 宣称完成走 `review`。  
宿主若支持 agentic-swe 技能则调用对应 skill；否则任何编码智能体按本文件 + `docs/workflow/` 执行同一契约。

- **车道（L1/L2/L3）**：由智能体按**本需求后果**判定，**不以文件数量为准**（多文件可很简单；少文件也可必须走流程）。看三点：可逆性、爆炸半径、验证强度；不清则上取一档；用户可否决档位。
  - **L1**：易反转、爆炸半径小、验证明确，且用户确认 → 可直接做（可不进 feature_list，跳过 spec/plan）
  - **L2**：有行为/验收、跨职责或需拆步 → 先 `spec.md` + `plan.md`，登记 feature_list，批准后实现（默认档）
  - **L3**：难反转或高爆炸半径（认证/支付/个人数据/对外接口/迁移/依赖大版本等）→ L2 + 按需 ADR / 回滚说明
- **教训**：重复踩坑写入约定或 `docs/workflow/lessons.md`（若有）

## 约定

- 注释、文档默认中文；标识符与命令保持英文
- 提交用 Conventional Commits
- **评审**：用子 agent（宿主无子 agent 则新会话 / 另一模型）；实现者不自我审查、不自批可合并
- **安全红线**：不把密钥写入仓库；不读 `.env`/私钥；私网工具与外连权限跟宿主走（本工作流不替代沙箱）
- （在此补充：命名、目录、错误处理）

## 上下文压缩

上下文紧张时：重写 `progress.md` 的「当前状态 / 关键决策 / 下一步」，保留 `active_id` 与未决阻塞；**不要改写或删除**「会话日志」已有条目。细日志以追加为准，不靠聊天记忆。
