# evidence 形状

`docs/workflow/feature_list.json` 里每项的 `evidence` **必须是数组**。

未完成 / 进行中：

```json
"evidence": []
```

标 `done` 前至少一条（`cmd` 用项目 `AGENTS.md` 里的真实验证命令）：

```json
"evidence": [
  {
    "cmd": "（AGENTS.md 的测试或完整验证命令）",
    "result": "exit 0; 摘要",
    "date": "YYYY-MM-DD"
  }
]
```

规则：

- `cmd` / `result` / `date` 均为非空字符串
- 没有实跑输出 → 不准写假 evidence，不准 `status=done`
- `progress.md`「验证结果」记过程；结案证据以 `feature_list` 为准
- 可选：若项目有 `--with-verify` 生成的脚本，可先跑它；**仍以 AGENTS.md 命令为真相源**
