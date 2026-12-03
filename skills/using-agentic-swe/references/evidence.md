# evidence 形状

`docs/workflow/feature_list.json` 里每项的 `evidence` **必须是数组**。

未完成 / 进行中：

```json
"evidence": []
```

标 `done` 前至少一条：

```json
"evidence": [
  {
    "cmd": "uv run pytest -q",
    "result": "exit 0; 12 passed",
    "date": "YYYY-MM-DD"
  }
]
```

规则：

- `cmd` / `result` / `date` 均为非空字符串
- 没有实跑输出 → 不准写假 evidence，不准 `status=done`
- `progress.md`「验证结果」记过程；结案证据以 `feature_list` 为准
- 有 `--with-verify` 时，`scripts/verify.py` 会先跑 `check_feature_list.py`
