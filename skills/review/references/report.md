# 评审表与结案

## 输出模板

```markdown
## 评审：<范围>

| 级别 | 文件:行 | 问题 | 建议 |
|---|---|---|---|

结论：可以合并 / 修完再合 / 不可合并
未覆盖：<没有能力判断的部分>
```

## 分级

- **Critical**：数据丢失、安全事故、主要功能不可用；必须修。
- **Important**：明确 bug 或设计缺陷；合并前修。
- **Suggestion**：可读性、命名、小重构；可延后，每次最多 5 条。

## 可以合并

1. 在即将合并的树上重跑完整测试。
2. feature：`status=done`，最终 `evidence` 非空（每项 `cmd`/`result`/`date`），`active_id=null`。
3. 更新 `progress.md`。
4. 用户选：合并 / PR / 保留。
5. 合并后清理 worktree。

## 不可合并 / 修完再合

- **保持** `status=in-progress`，**不要**清空 `active_id`（与外等 `blocked` 不同）。
- progress「阻塞」与会话日志写明 Critical/Important 与下一步。
- 无合格 `evidence` 或 plan 未勾完 → 不得 `done`。
