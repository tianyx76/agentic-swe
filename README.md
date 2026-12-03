# agentic-swe

软件工程工作流 + 项目管理：7 个情境触发的技能，覆盖规格、计划、执行、调试、评审，外加项目脚手架与状态。

技术栈无关；技术栈与 agent 适配层在具体项目 `init` 时再定。

## 范围（做什么 / 不做什么）

**做：** 项目脚手架（`AGENTS.md`、`progress.md`、`feature_list.json`、可选 Claude/Cursor/verify）+ 工作流技能（spec → plan → execute → review，异常 debug）。

**不做：** 模型 tool-loop / 运行时、记忆或 RAG 系统、多 agent 调度引擎、观察压缩、替代宿主沙箱与权限弹窗。

## 安全

- Claude 适配层：`settings.json` 对密钥类路径 `deny`（`.env`、credentials、私钥等）；不靠本插件扫描业务代码漏洞。
- `--with-verify` 时 Stop hook 可跑项目 `scripts/verify.py`（可选、须快）。
- **Lethal trifecta**（私网工具 + 不可信内容 + 外连）由宿主权限与项目约定约束；本插件不替代网关或沙箱。

## 安装

从 Git 仓库安装：

```bash
claude plugin marketplace add https://github.com/tianyx76/agentic-swe
claude plugin install agentic-swe@tian-tools
```

更新 / 卸载：

```bash
claude plugin marketplace update tian-tools
claude plugin update agentic-swe
claude plugin uninstall agentic-swe
```

不以 semver / tag / CHANGELOG 做发版管理；`main` 即当前内容。

## 7 个技能

| 技能 | 触发 | 产出 |
|---|---|---|
| `using-agentic-swe` | 继续上次 / 不确定用哪个 | 路由到具体技能 |
| `init` | 没有工作流 / 旧 CLAUDE.md 要迁移 | 缺失文件 + 合并后的 `AGENTS.md` |
| `spec` | 要加功能 / 改行为（须绿灯） | `intent.md` |
| `plan` | `intent.md` 已批准（须绿灯） | 带复选框的可执行 `plan.md` |
| `execute` | 有批准的 plan | 代码 + 勾选任务 + 每任务提交 |
| `debug` | bug / 测试失败 / 红灯 | 根因 + 回归测试 |
| `review` | 合并前 / 开 PR / 宣称完成 | 分级 findings + 验证 + 合并/PR/保留 |

`verify` 已折叠进 `execute` / `review`；`finish` 已折叠进 `review`；`retro` / `release` / `audit` 不再作为独立技能。

## 第一次初始化

```bash
/agentic-swe:init                         # 先问 agent，再 dry-run
/agentic-swe:init --apply --agents claude # 确认后写入
```

分层生成（模板在 `skills/init/templates/{core,claude,cursor,verify,global}/`）：

```
core/（始终）
  AGENTS.md
  docs/workflow/progress.md
  docs/workflow/feature_list.json

claude/（--agents claude）
  CLAUDE.md + .claude/settings.json

cursor/（--agents cursor）
  .cursor/rules/agentic-swe.mdc

verify/（--with-verify）
  scripts/verify.py
  scripts/check_feature_list.py

可选 --with-gitignore → .gitignore
```

默认 `--agents agents`（只核心）。验证命令写入 `AGENTS.md`；需要跨 agent 脚本门禁时再加 `--with-verify`。开 PR / 宣称完成走 `review`，不要用 `execute` 代替。

`feature_list.json` 管功能状态与证据；`plan.md` 管当前功能的实施步骤；同时只允许一个 `active_id`。`evidence` 为 `[{cmd, result, date}, ...]`；验证红灯时只许修到绿，禁止开新功能。

本地 / CI 可用纪律检查（不进 Stop hook）。`--with-verify` 时会生成 `scripts/check_feature_list.py`，且 `scripts/verify.py` **先**跑纪律再跑测试/lint：

```bash
python -I scripts/check_feature_list.py docs/workflow/feature_list.json
python -I scripts/verify.py
```

## 铁律

1. 任务完成后必须执行验证命令。
2. 禁止自己审查自己写的代码。
3. 硬规则进 hook（仅 Claude 且 `--with-verify`），偏好进记忆文件等。
4. 按问题规模执行：L1 直接做，L2 先 spec，L3 再加 ADR/审计/回滚。

## 限制

- 本机 `claude plugin eval` 对部分 case 可能报 `unrecognized_model`；scaffold 注入以实际 harness 为准。
- 插件技能主体面向 Claude Code；Codex/Cursor 主要通过 `AGENTS.md`（及可选 Cursor 规则）使用。
- CI 跑 pytest（含 `feature_list` 纪律）；`claude plugin eval` 手跑，不堵合并。
- 不做版本发布管理（无 CHANGELOG / 无 release tag）；清单里的 `version` 字段仅满足宿主元数据。
