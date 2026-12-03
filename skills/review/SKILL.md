---
name: review
description: "Use when a task or branch is implemented and before merge, opening a PR, or claiming done (评审 / code review / 开 PR / 做完了吗 / 能不能合并). Includes verification and merge/PR/keep decision. Do not self-approve as the sole implementer. Scope: agentic-swe repositories only."
---

# Review

目标不是“找点问题”，而是判断这次改动能不能安全合并。**实现者不能批准自己的代码。**

常见反例见 `references/antipatterns.md`（需要时再读）。

## 0. 先确认验证与 feature

1. 先做 `using-agentic-swe` 的「启动检查」中与 feature 相关的断言；完整验证须已由 `execute` 跑过并贴出输出；没有就先补跑；失败即停。
2. 读 `docs/workflow/feature_list.json`：当前 `active_id` 应对应本分支功能；`plan.md` 应已勾完。
3. `evidence` 为空数组 `[]` 或缺 `cmd`/`result`/`date` → 先补证据，再谈合并。

## 一、发起评审

### 1. 按四轮清单

| 轮次 | 看什么 |
|---|---|
| 正确性 | 是否符合 intent/plan 的验收标准；边界与错误路径；静默失败 |
| 安全 | 输入校验、注入、XSS、SSRF、硬编码密钥、权限边界 |
| 测试 | 新行为是否有测试；测试是否会在出错时真失败；有没有改断言 |
| 范围与文档 | 是否混入无关改动；测试/注释/文档/配置/CI/模板/评测是否与实现同真源；feature_list / progress 是否同步 |

先记录，不边审边改。

### 2. 换一个上下文

- **优先**：子 agent 或新会话评审；不要让实现者自批。
- 宿主没有子 agent：让用户开新会话粘贴 diff / 评审表，或由另一模型/同事按同一四轮清单审；实现者只整理材料，不写「可以合并」结论。
- **用户要求交接时**：整份覆盖 `docs/workflow/HANDOFF.md`（目的=仅评审，写清期望产出与材料指针），progress「当前交接」标 active；未要求则不要写 HANDOFF。
- 若已安装专门的 PR 评审工具/命令，可跑一遍并把 Critical/Important 并入本表；没有则跳过。

### 3. 分级

- **Critical**：数据丢失、安全事故、主要功能不可用；必须修。
- **Important**：明确 bug 或设计缺陷；合并前修。
- **Suggestion**：可读性、命名、小重构；可延后，每次最多 5 条。

输出引用 `文件:行`，不要“看起来没问题”。

## 二、处理评审意见

1. 逐条判断，不要条件反射式同意。
2. 对每条：读代码/文档，确认问题是否真实；有疑问就要求证据或复现。
3. 接受：写失败测试 → 修复 → 验证。
4. 不接受：说明技术理由，引用代码或行为。
5. 不确定：先复现或做最小实验，再决定。
6. 修完后重新跑完整验证，并让评审者复看 Critical/Important。

## 三、结论

```markdown
## 评审：<范围>

| 级别 | 文件:行 | 问题 | 建议 |
|---|---|---|---|

结论：可以合并 / 修完再合 / 不可合并
未覆盖：<没有能力判断的部分>
```

### 可以合并

1. 在即将合并的树上重跑完整测试。
2. 将该 feature：`status=done`，写入最终 `evidence`（非空数组，每项含 `cmd` / `result` / `date`），`active_id=null`。
3. 更新 `progress.md`（Active Feature / 验证结果 / 下一步）。
4. 让用户选择：合并 / PR / 保留。
5. 合并后清理 worktree。

### 不可合并 / 修完再合

- **保持** `status=in-progress`，**不要**清空 `active_id`（与外等用的 `blocked` 不同：评审未过仍是进行中）。
- 在 `progress.md` 的「阻塞」与会话日志写明 Critical/Important 与下一步。
- 无合格 `evidence` 或 plan 未勾完 → 不得标 `done`，不得称完成。
