---
name: debug
description: >-
  Use when a bug, test failure, unexpected behavior, or red baseline appears:
  find root cause before fixing (调试 / systematic debugging / 修到绿). Prefer
  over spec when the user reports failures. Scope: agentic-swe repositories only.
---

# Debug

**铁律：没有完成根因调查，不提出修复。** 症状修复不算修复。

## 启动检查

先做 `using-agentic-swe` 的「启动检查」（红灯时本 skill 是唯一允许推进的路径）。记下 `active_id`；**修绿之前不要切换 `active_id` 或开新功能。**

## 四阶段

1. **找根因**：读全错误/堆栈；稳定复现；看最近改动；多组件则先定位失败层。
2. **找模式**：对比能工作的同类路径；一次一个假设。
3. **假设与实验**：写下可证伪假设；最小实验；错了就换假设，不叠补丁。
4. **修复**：先写复现失败测试 → 最小修复 → 相关测试再按需完整验证 → 教训追加进 progress。

## 红旗 / 合理化

| 借口 | 现实 |
|---|---|
| “应该是这里 / 先改这个试试” | 没复现、没假设就是猜 |
| “简单问题不用流程” | 简单 bug 也有根因；流程更快 |
| “先修好再写测试” | 没失败测试的修复留不住 |
| “再试一次补丁” | 两次失败 → 回阶段 1；三次 → 怀疑架构，停手问人 |

## 根因不可达

阶段 1–3 仍无法稳定复现/证伪：把假设链与实验写入 progress；求助或 `blocked`；**仍禁止**切换 `active_id`、开新功能。

## 完成

按 `AGENTS.md` 跑完整验证后再结束；更新 progress 验证结果与下一步。`feature_list` 相关状态保持，除非本 bug 本身就是进行中功能的一部分。
