---
name: review
description: >-
  Use when a task or branch is implemented and before merge, opening a PR, or
  claiming done (评审 / code review / 开 PR / 做完了吗 / 能不能合并). Includes
  verification and merge/PR/keep. Do not self-approve as sole implementer.
  Scope: agentic-swe repositories only.
---

# Review

判断这次改动能不能安全合并。**实现者不能批准自己的代码。**

反例见 [antipatterns.md](references/antipatterns.md)；结案模板见 [report.md](references/report.md)。

## 启动检查

1. `using-agentic-swe` 启动检查中与 feature 相关的断言；完整验证须已实跑；没有就先补；失败即停。
2. `feature_list`：`active_id` 对应该功能；`plan.md` 勾完；`evidence` 非空且含 `cmd`/`result`/`date`。

## 发起评审

四轮（先记后改）：正确性（对照 spec/plan）→ 安全 → 测试（会不会真失败）→ 范围与文档（交付面是否齐）。

换上下文：优先子 agent / 新会话；**宿主没有子 agent** 时让用户开新会话或另一模型按同一清单审，实现者只整理材料。用户要求交接时才写 `HANDOFF.md`。

分级与输出表见 [report.md](references/report.md)。引用 `文件:行`。

## 处理意见

逐条核实，不条件反射同意。接受 → 失败测试 → 修 → 验证。不接受 → 技术理由。修完重跑完整验证，Critical/Important 须复看。

## 结论

按 [report.md](references/report.md) 输出。可以合并 → `done` + evidence + `active_id=null` + 用户选合并/PR/保留。  
不可合并 / 修完再合 → **保持** `in-progress`，不要清空 `active_id`（与外等 `blocked` 不同）；无合格 evidence 或 plan 未勾完不得称完成。
