---
name: plan
description: >-
  Use when an approved spec.md exists and you need an executable plan with
  checkboxes, files, failing tests, and verification before coding (写实施计划 /
  writing plans / 拆任务). Do not use when verify is red (debug) or when the user
  only wants a product brief (spec). Scope: agentic-swe repositories only.
---

# Plan

把已批准的 `spec.md` 变成执行者不用重新做决定的计划。写完先给用户看，批准后交给 `execute`。

`plan.md` = 怎么做；`feature_list.json` = 做什么/状态/证据。本 skill **不**占 `active_id`。

## 启动检查

先做 `using-agentic-swe` 的「启动检查」。**红灯则停止，改走 `debug`。**

## 流程

1. **读**：`spec.md`（权威）、对应 `feature_list` 项、`AGENTS.md`、相关代码/测试。
2. **先定文件结构**：新建/修改文件 + 一句话职责；按职责拆，沿用现有模式。
3. **拆任务**：最小可独立验证单元；默认自带测试周期。有行为 → 失败测试名必有；**无自动化测试**须写明理由 + 人工/命令验证。
4. **写 `plan.md`**：模板与字段见 [shape.md](references/shape.md)。
5. **自检**：每任务有验证；接口前后一致；无“以后再说”；范围尊重非目标；`feature_list` 挂上 `plan` 指针，**保持** `status=not-started`，**不**设置 `active_id`。
6. **请用户批准**；批准后调用 `execute`。不要在本 skill 改源码。
