---
name: execute
description: >-
  Use when an approved plan.md exists and implementation should start or resume
  (执行计划 / executing plans / 按计划写代码). Do not invent scope (spec/plan), fix
  a red baseline first (debug), or approve merge/PR (review). Scope: agentic-swe
  repositories only.
---

# Execute

计划已经做完思考。按计划实现，用测试证明每一步，留下能跨会话恢复的记录。

**同一变更交付面**：行为变了须同轮改齐实现、测试、注释、文档与受影响配套。反例见 [antipatterns.md](references/antipatterns.md)。

## 启动检查

1. 先做 `using-agentic-swe` 的「启动检查」。**失败则只修到绿；改走 `debug`。**
2. 读 `plan.md`、`spec.md`、`feature_list.json`；冲突以 spec 为准。
3. 设唯一进行中：`active_id` + `status=in-progress`（至多一个）。
4. 干净工作区；在 `feat/<slug>` 或 `fix/<slug>` 上做；非用户同意不要在 main 直接改。
5. 同步 `progress.md`；计划复选框是持久记录。

## 执行模式

默认**内联**当前会话。有 subagent 且任务独立可分子 agent。有共享文件/接口勿并行。模式开干前选定，写入 progress；**不要中途混用**。正式合并 / 开 PR / 宣称完成仍须 `review`。

## 每个任务

1. 读文件、测试、验证命令。
2. plan 要求测试 → **先写失败测试并看它因正确原因失败**；已标「无自动化测试」则只跑约定验证。
3. 最小实现；不顺手重构无关代码。
4. 跑任务验证；读完整输出。
5. 提交（Conventional Commits，一任务一提交）；勾选 plan；更新 progress。仅用户显式要求时写 `HANDOFF.md`。

## TDD 铁律

- 有行为：没有失败测试不写实现（spike 须同意且不合并）。
- 不改断言迁就实现；修 bug 先写复现失败测试。
- 已声明无自动化测试：勿补假测试。

## 偏离与停下

计划有问题 → `Ruling: <决定> — <理由> — <错了的代价>` 写入 progress/任务，继续。  
只在这四种情况停问：不可逆/破坏性；安全敏感；工作区外副作用（合并/推送/发布）；计划坏到全是猜。

## 完成前

任务中跑相关测试。全部勾选后跑 `AGENTS.md` 完整验证（须可日常跑），写入 progress「验证结果」与 `evidence` 草稿。**不标 `done`。** 然后进入 `review`。
