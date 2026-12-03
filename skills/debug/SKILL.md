---
name: debug
description: "Use when a bug, test failure, unexpected behavior, or red baseline verify appears: find root cause, add a regression test, then fix (调试 / systematic debugging / 修到绿). Prefer this over spec when the user reports failures. Scope: agentic-swe repositories only."
---

# Debug

**铁律：没有完成根因调查，不提出修复。** 症状修复不算修复。

## 0. 启动检查

先做 `using-agentic-swe` 的「启动检查」（红灯时本 skill 是唯一允许推进的路径）。读 `feature_list.json`：记下当前 `active_id`；**修绿之前不要切换 `active_id` 或开新功能。**

## 阶段 1：找根因

1. 完整读错误信息、堆栈、日志；不要跳过警告。
2. 稳定复现：记录最小步骤；不能稳定复现就先收集数据，不要猜。
3. 看最近改动：`git diff`、`git log`、依赖与配置变化。
4. 多组件系统：在组件边界加日志，确认数据在哪一层变形；先定位失败组件，再深入。

## 阶段 2：找模式

- 在代码库里找同类代码是怎么工作的。
- 对比“能工作的路径”和“失败的路径”，列出差异。
- 一次只验证一个假设。

## 阶段 3：假设与实验

- 写下一个可证伪的假设：`如果 X，则 Y`。
- 用最小实验验证；记录结果，不要同时改多处。
- 假设错了就更新，不要叠加补丁。

## 阶段 4：修复

1. **先写能复现 bug 的失败测试**，确认它在修复前失败。
2. 做最小修复，让测试通过。
3. 先跑相关测试；修好后再按需跑完整验证（勿一上来全量重扫）。
4. 如果同类 bug 可能出现，补防御或注释；不要过度设计。
5. 把根因与教训写进 `docs/workflow/progress.md` 的会话日志（只追加）。

## 红旗

- “应该是这里”“先试试改这个”。
- 没复现就开始改。
- 连续两次修复都没解决——回到阶段 1。
- 为了过测改断言或跳过测试。

## 根因不可达

阶段 1–3 反复仍无法稳定复现或证伪时：

1. 把假设链、已做实验、排除项写进 `progress.md` 会话日志。
2. 停手求助用户，或标 `known-issue` / 外等（可 `blocked`），**不要**猜补丁合入。
3. 修绿之前仍禁止切换 `active_id`、开新功能。

## 完成

跑完整验证（按 `AGENTS.md` 命令）后再结束；不要只说“修好了”。更新 progress 的验证结果与下一步。
