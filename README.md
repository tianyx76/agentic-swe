# agentic-swe

[![ci](https://github.com/tianyx76/agentic-swe/actions/workflows/ci.yml/badge.svg)](https://github.com/tianyx76/agentic-swe/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

软件工程工作流 + 项目管理：7 个情境触发的技能，覆盖规格、计划、执行、调试、评审，外加项目脚手架与状态。

**通用性插件**（技术栈无关、多智能体契约同一套）；形态对齐 [Claude Code Skills/Plugins](https://code.claude.com/docs/en/skills)。栈与宿主适配层在项目 `init` 时再定。

## 范围（做什么 / 不做什么）

**做：** 项目脚手架（`AGENTS.md`、`progress.md`、`feature_list.json`、`HANDOFF.md`、可选 Claude/Cursor/verify）+ 工作流技能（spec → plan → execute → review，异常 debug）。

**不做：** 模型 tool-loop / 运行时、记忆或 RAG 系统、多 agent 调度引擎、观察压缩、替代宿主沙箱与权限弹窗。

改行为时按「同一变更交付面」：实现、测试、注释、文档，以及受影响的配置 / CI / 模板 / 示例 / 评测一并改齐（与语言无关）。

**验证真相源**：始终是项目 `AGENTS.md` 里的命令字符串。`--with-verify` 生成的脚本只是可选增强。

## 安全

- Claude 适配层：`settings.json` 对密钥类路径 `deny`（`.env`、credentials、私钥等）；不靠本插件扫描业务代码漏洞。
- `--with-verify` 时 Stop hook 可跑项目验证脚本（可选、须快；仅 Claude）。
- **Lethal trifecta**（私网工具 + 不可信内容 + 外连）由宿主权限与项目约定约束；本插件不替代网关或沙箱。

## 安装（按宿主）

### Claude Code（参考实现，插件技能）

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

技能命令形如 `/agentic-swe:init`、`/agentic-swe:spec`（见官方 [Skills](https://code.claude.com/docs/en/skills) / [Plugins](https://code.claude.com/docs/en/plugins/components)）。

### Cursor / Codex / 其它读 AGENTS 的智能体

1. 用任意方式拿到本仓库后，在目标项目跑 init 的 **core**（`--agents agents` 或 `codex`），或手工放入 `AGENTS.md` + `docs/workflow/progress.md` + `feature_list.json`。
2. Cursor 可再加 `--agents cursor`（生成 `.cursor/rules/`）。
3. Codex 等：只依赖 core；按 `AGENTS.md` 与 `docs/workflow/` 执行同一工作流（不必加载 Claude 技能协议）。

跨宿主成功标准：**同一套文件契约**，不是同一套插件 API。

## 7 个技能

| 技能 | 触发 | 产出 |
|---|---|---|
| `using-agentic-swe` | 继续上次 / 不确定用哪个 | 路由到具体技能 |
| `init` | 没有工作流 / 旧 CLAUDE.md 要迁移 | 缺失文件 + 合并后的 `AGENTS.md` |
| `spec` | 要加功能 / 改行为（须绿灯） | `spec.md` |
| `plan` | `spec.md` 已批准（须绿灯） | 带复选框的可执行 `plan.md` |
| `execute` | 有批准的 plan | 代码 + 勾选任务 + 每任务提交 |
| `debug` | bug / 测试失败 / 红灯 | 根因 + 回归测试 |
| `review` | 合并前 / 开 PR / 宣称完成 | 分级 findings + 验证 + 合并/PR/保留 |

`verify` 已折叠进 `execute` / `review`；`finish` 已折叠进 `review`；`retro` / `release` / `audit` 不再作为独立技能。

## 第一次初始化

```bash
/agentic-swe:init
# python -I <skill>/scripts/check_init.py --target <项目> --list --agents agents
# python -I <skill>/scripts/check_init.py --target <项目> --apply --agents agents
# python -I <skill>/scripts/check_init.py --target <项目> --agents agents   # 验收
```

智能体问清选项；唯一脚本 `check_init.py` 负责计划 / 创建 / 验收（对齐 harness 式 create+validate）。

分层生成（脚手架在插件根 `scaffold/{core,claude,cursor,verify,global}/`；skill 目录保持浅层）：

```
core/（始终）
  AGENTS.md
  docs/workflow/progress.md
  docs/workflow/feature_list.json
  docs/workflow/HANDOFF.md

claude/（--agents claude）
  CLAUDE.md + .claude/settings.json

cursor/（--agents cursor）
  .cursor/rules/agentic-swe.mdc

verify/（--with-verify，可选增强）
  scripts/verify.py
  scripts/check_feature_list.py

可选 --with-gitignore → .gitignore
```

默认 `--agents agents`（只核心）。验证命令写入 `AGENTS.md`；需要脚本门禁时再加 `--with-verify`（非必需）。开 PR / 宣称完成走 `review`。

`feature_list.json` 管功能状态与证据；`plan.md` 管当前功能的实施步骤；同时只允许一个 `active_id`。`evidence` 为 `[{cmd, result, date}, ...]`；验证红灯时只许修到绿，禁止开新功能。`HANDOFF.md` 仅在用户**显式**要求交接时整份覆盖（换智能体 / 新会话接力）；默认收工只更新 `progress.md`。

可选增强示例（有 `--with-verify` 时）：

```bash
python -I scripts/check_feature_list.py docs/workflow/feature_list.json
python -I scripts/verify.py
```

## 铁律

1. 任务完成后必须按 `AGENTS.md` 执行验证命令。
2. 评审用子 agent（或新会话 / 另一模型）；禁止自己审查自己写的代码。
3. 硬规则进 hook（仅 Claude 且 `--with-verify`），偏好进记忆文件等。
4. 按问题规模执行：L1 直接做，L2 先 spec，L3 再加 ADR/审计/回滚。
5. 同一变更交付面：实现 + 测试 + 注释/文档 + 受影响配套；只改实现源文件不算完成。
6. 会话交接须用户显式触发；不要默认每次收工写 `HANDOFF.md`。

## 插件清单（三宿主）

| 宿主 | 清单 | 说明 |
|---|---|---|
| Claude Code | `.claude-plugin/plugin.json` + `marketplace.json` | 官方：manifest 可选但建议有；技能默认扫根目录 `skills/`；marketplace `source` 用 `./` |
| Codex | `.codex-plugin/plugin.json` | 兼容布局；须 `skills: "./skills/"`；`interface` 供目录展示；无 hooks 时勿写空 `hooks:{}` |
| Cursor | `.cursor-plugin/plugin.json` | 单插件仓无需 `marketplace.json`；显式 `skills: "./skills/"`；无 hooks/MCP 时省略对应字段 |

刻意**不写 `version`**（以 `main` 为真相源）。Claude `plugin validate` 可能对缺 version / 缺 icon 报警，属已知警告。新 Codex 也支持根目录 Agent Plugins `plugin.json`；本仓仍用 `.codex-plugin` 兼容层，避免与 Claude/Cursor 清单冲突。

## 开发（本仓库）

```bash
python -m pip install pytest ruff pyright
python -m ruff check .
python -m pyright skills tests
python -m pytest tests -q
```

`claude plugin validate .` 可检查 Claude 清单（缺 `version` / icon 为已知警告）。`claude plugin eval` 手跑，不堵合并。

## 限制

- 本机 `claude plugin eval` 对部分 case 可能报 `unrecognized_model`；scaffold 注入以实际 harness 为准。
- 插件技能打包形态面向 Claude Code；其它宿主通过 **core 文件契约** 使用同一工作流。
- CI 跑插件自测；评测不进默认 CI。

## 安全与许可证

- 漏洞私下报告见 [.github/SECURITY.md](.github/SECURITY.md)。
- 许可证：[MIT](LICENSE)。
