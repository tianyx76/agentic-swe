---
name: spec
description: >-
  Use when the user wants a feature or behavior change with acceptance criteria
  before coding (写规格 / brainstorming / 需求访谈 / 加功能). Also when scope is
  unclear or they jump straight to implementation. Do not use for red baseline
  or bug/test failure (use debug). Scope: agentic-swe repositories only.
---

# Spec

**先想清楚，再写代码。** 本 skill 只产出 `spec.md` 并登记 `feature_list`，不写 plan、不改源码。

## 启动检查

先做 `using-agentic-swe` 的「启动检查」。**红灯则停止，改走 `debug`。** 已有其它 `in-progress` 时，先收尾或标清阻塞，再开新规格。

## 流程

1. **读约定**：`AGENTS.md`、`feature_list.json`、已有 `docs/specs/` / `docs/adr/`。
2. **访谈**：一次一问，最多 7 题；能从代码/文档回答的不要问。题单与车道判定见 [shape.md](references/shape.md)。
3. **L1**：易反转、爆炸半径小、验证明确 → 建议直接做；**用户确认后**停止本 skill（可不改 feature_list）。
4. **写 `spec.md` + 登记 feature**：形状与 `evidence`：`[]`、**不要**设置 `active_id`、`id` 用 **max+1** → [shape.md](references/shape.md)。
5. **请用户确认**。没有确认，不进入 plan。

用户不愿访谈或只给一句话：用可推断内容写「待确认」spec（开放问题列满），**仍须确认后才能 plan**。

## 交接

批准后调用 `plan`；不要自己实现。
