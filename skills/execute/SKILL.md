---
name: execute
description: "Use when an approved plan.md exists and implementation should start or resume (执行计划 / executing plans / 按计划写代码). Do not use to invent scope (use spec/plan), to fix a red baseline first (use debug), or to approve merge/PR (use review). Scope: agentic-swe repositories only."
---

# Execute

计划已经做完思考。你负责按计划实现、用测试证明每一步，并留下能跨会话恢复的记录。

每个任务改行为时，同步更新注释、文档与受影响配套（配置 / 模板 / 示例 / 评测等）；只改实现源文件不算完成（与语言无关）。

常见反例见 `references/antipatterns.md`（偏离时再读）。

## 0. 准备

1. 先做 `using-agentic-swe` 的「启动检查」。**失败则只修到绿，禁止开新功能或切换 `active_id`；改走 `debug`。**
2. 读 `plan.md`、`spec.md`、`docs/workflow/feature_list.json`；冲突以 spec 为准。
3. 将本功能设为唯一进行中：`active_id = feature_id`，该项 `status = in-progress`。若已有其它 `in-progress`：先收尾，或标 `blocked`（外等/冲突暂停）并保证至多一个 `in-progress` 对应 `active_id`。评审未过不要用 `blocked` 代替，应保持 `in-progress`。
4. 确认工作区干净；在 `feat/<slug>` 或 `fix/<slug>` 分支上工作。不要在 main/master 上直接实现，除非用户明确同意。
5. 需要隔离时用 git worktree；不需要就留在当前分支。
6. 给每个任务建 todo；计划复选框是持久记录。同步 `progress.md` 的 Active Feature / 验证结果 / 下一步。

## 执行模式

- **内联（默认）**：当前会话逐任务执行；结束前做实现者自检（对照 plan/验收），**正式合并 / 开 PR / 宣称完成仍须 `review`**，不算自批通过。
- **子 agent**：harness 有 subagent 且任务相对独立时，每个任务交给新上下文实现，再进入 `review`。
- **并行**：任务之间没有共享状态时，可以并行分发；有共享文件/接口时不要并行。注意：并行指实现任务，不是并行多个 feature。

模式由**当前实现者**在开干前按任务独立性与宿主能力选定（默认内联），写入 progress「下一步」一句即可；**不要中途混用**。

## 每个任务

1. 读任务的文件、测试、验证命令。
2. **若 plan 要求测试：先写失败测试，运行并确认它因正确的原因失败。** 若 plan 已标明「无自动化测试」，跳过本步，只跑约定的验证命令。
3. 写最小实现让验证通过；不要顺手重构无关代码。
4. 跑任务里的验证命令；读完整输出。
5. 提交（Conventional Commits，一个任务一个提交）。
6. 勾选 `plan.md` 的复选框。
7. 更新 `progress.md` 的 Active Feature、「验证结果」、下一步；会话结束时追加日志。仅当用户显式要求交接时覆盖 `docs/workflow/HANDOFF.md`（不要默认每次收工写 HANDOFF）。

## TDD 铁律

- 有行为代码时：没有失败测试就不写实现（探索性 spike 需用户同意，且不合并）。
- 测试通过后不要改断言来迁就实现。
- 修 bug 先写能复现的失败测试。
- plan 已声明无自动化测试的任务：以写明的命令/人工检查为准，不要补假测试充数。

## 偏离计划

计划有问题时先裁决，不要偷偷改：

`Ruling: <决定> — <理由> — <错了的代价>`

把裁决写进 `progress.md` 的会话日志或计划的对应任务下，然后继续。

## 何时停下

只有这四种情况停下来问：

1. 不可逆或破坏性操作。
2. 安全敏感操作。
3. 工作区之外的副作用（合并、推送、发布）。
4. 计划坏到每条路都是猜。

其他情况继续执行，不要每完成一个任务就问“继续吗”。

## 完成前验证

任务进行中优先跑**与本任务相关**的测试/命令，勿每步全量重扫。全部任务勾选后，再跑完整验证：**以 `AGENTS.md`「完整验证」为准**（该命令须可日常跑；过重先改 AGENTS 命令）。若项目另有可选 `scripts/verify.py`，可作增强，不能替代 AGENTS。把命令与结果写入 `progress.md`「验证结果」，并写入该 feature 的 `evidence` 草稿（数组，元素为 `{cmd, result, date}`）。工具缺失就列在“未运行”。失败即停；没有新输出不说完成。**此时尚不标 `done`。**

## 完成

全部任务勾选、验证通过后，进入 `review`。
