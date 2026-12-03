# 进度与会话交接

> 进度真相 + 下次怎么接着干。只追加会话日志；上面「当前*」整段可改写。

## 当前状态

- 最近更新：{{DATE}}
- 当前目标：
- Active Feature：（与 `feature_list.json` 的 `active_id` 一致；无则 `null`）
- 当前交接：无 | `docs/workflow/HANDOFF.md`（active|closed）
- 分支 / 提交：
- 计划：（指向当前 `plan.md`，若有）
- 进行中：
- 阻塞：
- 下一步：（下一次会话的第一条动作）

## 关键决策

- **[决策]**：…
  - 背景：
  - 备选：

## 本会话改动的文件

- `path` — 简述

## 验证结果（本会话）

| 检查 | 命令 | 结果 | 备注 |
|---|---|---|---|
|  |  |  |  |

功能结案证据写进 `feature_list.json` 的 `evidence`（`[{cmd, result, date}, ...]`）；这里记过程（含失败）。

## 下次启动

1. 读 `AGENTS.md`
2. 读本文件 + `feature_list.json`；若「当前交接」为 active，再读 `HANDOFF.md`
3. 跑完整验证；红则只修到绿
4. 从 HANDOFF「下一步」或本文件「下一步」接着做

## 会话日志（只追加）

### {{DATE}}
- 完成：
- 决策：
- 改动：
- 验证：
- 遗留 / 给下次：
