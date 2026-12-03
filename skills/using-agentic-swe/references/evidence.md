# evidence 形状

`docs/workflow/feature_list.json` 里每项的 `evidence` **必须是数组**。

未完成 / 进行中：

```json
"evidence": []
```

标 `done` 前至少一条（优先贴结案时的「完整验证」；任务中的相关测试可另记）：

```json
"evidence": [
  {
    "cmd": "（AGENTS.md 的完整验证或相关测试命令）",
    "result": "exit 0; 摘要",
    "date": "YYYY-MM-DD"
  }
]
```

规则：

- `cmd` / `result` / `date` 均为非空字符串
- 没有实跑输出 → 不准写假 evidence，不准 `status=done`
- 验证宜轻：证据要有，但不要为凑证据跑过重套件；完整验证命令本身应可日常跑
- `progress.md`「验证结果」记过程；结案证据以 `feature_list` 为准
- 可选：若项目有 `--with-verify` 生成的脚本，可先跑它；**仍以 AGENTS.md 命令为真相源**
