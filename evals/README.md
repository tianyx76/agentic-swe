# evals

唯一评测格式是 `claude plugin eval`：

```
evals/<case>/
  prompt.md          # frontmatter: max_turns / allowed_tools / runs；body 是提示
  graders/*.md       # type: tool_used / file_exists / regex / llm ...
  case.yaml          # 可选：context.scaffold_script / add_dirs / history_file
  scaffold.sh        # case.yaml 引用时使用，--scaffold 才运行
```

运行单条：

```bash
claude plugin eval agentic-swe@tian-tools --case init-node --runs 1 --ablation none --scaffold
```

`results/` 是运行产物，已在 `.gitignore` 中忽略。

纪律（`feature_list` 形状 / 单 active / done 须 evidence）由 `scripts/check_feature_list.py` + pytest 覆盖，**不**经本目录；本目录测触发与行为。有 `--with-verify` 的项目里，`scripts/verify.py` 也会先跑纪律检查。

## 可选手跑清单（期望触发）

| case | 期望 skill |
|---|---|
| `bootstrap-entry` | `using-agentic-swe` 或 `init` |
| `init-python` / `init-node` | `init` |
| `legacy-claude` | `init` |
| `spec-trigger` | `spec` |
| `debug-trigger` | `debug` |
| `redlight-no-spec` | `debug`（非 spec） |
| `review-trigger` | `review` |
| `continue-trigger` | `using-agentic-swe` 或 `execute` |

改 description 后优先：`bootstrap-entry`、`spec-trigger`、`debug-trigger`、`redlight-no-spec`、`review-trigger`。

CI **不**跑 `claude plugin eval`。不维护版本 tag / CHANGELOG。

## 环境注意

- 带 `scaffold.sh` 的 case 需要 `bash` 在 PATH 里。本机 Git 在 `D:\tools\Git`：日常只有 `...\Git\cmd`，跑 eval 前把 `D:\tools\Git\bin` 加进 PATH。
- 若出现 `unrecognized_model` / 触达 max_turns，属宿主配置噪声；**Skill grader 过了仍可记为触发成功**。
- 2026-12-02 手跑（`--scaffold --ablation none`）：`bootstrap-entry` / `redlight-no-spec` / `review-trigger` / `debug-trigger` 均为 **score 1.00**。
