---
name: plan
description: "Use when spec.md is approved, before code: turn it into an executable plan with checkboxes, files, failing tests, and verification (写实施计划 / writing plans / 拆任务). Do not use when verify is red (use debug) or when the user only wants a product brief without a plan (use spec). Scope: agentic-swe repositories only."
---

# Plan

把已批准的 `spec.md` 变成执行者不用重新做决定的计划。计划写完先给用户看，批准后交给 `execute`。

`plan.md` = 当前功能怎么做；`feature_list.json` = 做什么/状态/证据。本 skill 只写步骤并挂指针，不占 `active_id`。

## 0. 启动检查

先做 `using-agentic-swe` 的「启动检查」。**红灯则停止本 skill，改走 `debug`。**

## 1. 读

- `docs/specs/<...>/spec.md`（权威）
- `docs/workflow/feature_list.json` 中对应项
- `AGENTS.md` 的命令与约定
- 相关代码与测试，确认接口、命名、现有模式

## 2. 先定文件结构

列出要新建/修改的文件，每个文件一句话职责。文件按职责拆，不按技术层拆；现有项目沿用已有模式。

## 3. 拆任务

任务是**最小可独立验证的单元**：默认自带测试周期，值得一次独立评审。2–5 分钟能完成；把脚手架、配置、文档折进需要它的任务。

每个任务必须写清：

- 文件（新建/修改）
- 先写的失败测试（测试名）——**默认必有**
- 实现要点（接口、签名、关键值）
- 验证命令与预期
- 提交信息

**无自动化测试意义**的任务（纯文档、文案、无逻辑配置等）：在该任务下写明 `测试：无（理由）` + 具体人工/命令验证步骤；不要硬造空测试。

## 4. 写 plan.md

路径：`docs/specs/<...>/plan.md`。

```markdown
# 实施计划

> 交给 agentic-swe:execute 逐条执行；用 `- [ ]` 跟踪。

**目标：** 一句话
**规格：** `docs/specs/<...>/spec.md`
**feature_id：** feat-XXX
**架构：** 2–3 句

## 全局约束
- 版本、依赖、命名、平台要求；从 spec 原样抄

## 审查重点
- spec 没写、但最可能出问题的输入或失败模式，每条一个
  （例：空输入、超时半成功、权限拒绝后状态是否回滚）

## 任务

- [ ] 任务 1：...
  - 文件：`path`（新建/修改）
  - 失败测试：`（测试名或路径；跟项目栈约定）`
  - 实现：...
  - 验证：`（AGENTS.md 中的测试/验证命令或本任务专用命令）`
  - 提交：`feat(<scope>): <与本任务一致的中文简述>`

- [ ] 任务 2：...
```

用户批准后：在 `feature_list.json` 对应项写入 `plan` 路径；**保持** `status=not-started`，**不**设置 `active_id`。

## 5. 自检

- 每个任务都有验证命令；有代码行为的任务有失败测试，或已标明「无自动化测试」及理由。
- 任务之间的接口一致（前一个产出 = 后一个消费）。
- 没有“以后再说”的占位。
- 改动范围与 spec 的非目标一致。
- feature_list 已挂上 `plan` 指针。

## 6. 交接

请用户批准 `plan.md`；批准后调用 `execute`。不要在这个 skill 里改源码。
