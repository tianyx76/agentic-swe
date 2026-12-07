---
name: init
description: >-
  Use when a repo has no reliable agent harness, or agents forget context, drift
  out of scope, claim done without verification, or cannot resume across sessions
  (初始化工作流 / 迁移 CLAUDE.md / bootstrap / harness). Also when creating or
  repairing AGENTS.md, progress.md, feature_list.json, or HANDOFF. Prefer this
  over ad-hoc file creation. Scope: agentic-swe workflow setup.
allowed-tools: Bash(python -I "${CLAUDE_SKILL_DIR}/scripts/check_init.py" *)
---

# Init

给仓库装上**够小、智能体真会跟**的工作流脚手架。机械落盘与验收交给脚本；你负责侦察、问清选项、合并旧内容、解释结果。

`python -I`：隔离 `PYTHONPATH` 等，跑本 skill 自带脚本。

## 核心模型

| 子系统 | 最小产物 | 作用 |
|---|---|---|
| 指令 | `AGENTS.md`（可选 `CLAUDE.md`） | 启动路径、工作规则、完成定义 |
| 状态 | `feature_list.json`、`progress.md` | 当前功能、状态、证据、下一步 |
| 验证 | `AGENTS.md` 命令（可选 `scripts/verify.py`） | 声称完成前必须实跑 |
| 范围 | 一次一个 `active_id` / 完成标准 | 防越界与半成品 |
| 生命周期 | `HANDOFF.md`（显式交接）+ 收工更新 progress | 跨会话可续跑 |

脚手架在插件根 `scaffold/`（由脚本读取，你不要手拷目录树）。

## 先做

1. 看已有：`AGENTS.md` / `CLAUDE.md`、`docs/workflow/*`、验证命令、清单文件。
2. 只问推不出来的：宿主适配（`claude` / `cursor` / 只要核心）、是否 `--with-verify`、是否生成 `.gitignore`、可否写盘。
3. 默认**最小核心**；不要替用户默认塞 Claude/Cursor。别人的仓库先问再写。
4. 基线红了先修到绿，再扩结构。

## 常见任务

### 创建 / 补齐

```bash
python -I "${CLAUDE_SKILL_DIR}/scripts/check_init.py" --target <项目> --list --agents <选择> [--with-verify] [--with-gitignore]
python -I "${CLAUDE_SKILL_DIR}/scripts/check_init.py" --target <项目> --stack [--with-verify]
# 用户确认后：
python -I "${CLAUDE_SKILL_DIR}/scripts/check_init.py" --target <项目> --apply --agents <选择> [--with-verify] [--with-gitignore]
python -I "${CLAUDE_SKILL_DIR}/scripts/check_init.py" --target <项目> --agents <选择> [--with-verify] [--with-gitignore]
```

`--list` / `--stack` 给用户看计划与占位符；`--apply` 只建**缺失**文件（不覆盖）；最后一条无 `--apply` 为验收，必须 `OK`。

说明创建了什么、用户还要改哪些占位/约定。旗标与栈探测细节见 [setup.md](references/setup.md)。

### 审计 / 修复

跑同上验收命令。缺文件 → 再 `--apply` 补齐。已有 `AGENTS.md`/`CLAUDE.md` 需合并时：读旧文 + 模板结构，项目事实进 `AGENTS.md`，`CLAUDE.md` / Cursor 规则只留「项目规则在 AGENTS.md 中。」；不生成 `.bak`，回滚靠 git。合并后再验收。

迁移要点（旧 `intent.md`→`spec.md`、`evidence` 改数组、旧 handoff 文件）见 [setup.md](references/setup.md)。

### 全局层（可选）

```bash
python -I "${CLAUDE_SKILL_DIR}/scripts/check_init.py" --global --list
python -I "${CLAUDE_SKILL_DIR}/scripts/check_init.py" --global --apply
python -I "${CLAUDE_SKILL_DIR}/scripts/check_init.py" --global
```

不改 `~/.claude/settings.json`。

## 设计规则

- 根指令文件要短：路由与不变量，不是手册。
- 验证命令写进 `AGENTS.md`，且可日常跑（验证宜轻）。
- 标 `done` 必须有实跑 evidence；同时只许一个进行中功能。
- 进度靠 `progress.md` / `feature_list` 追加，不靠聊天记忆。
- 覆盖已有文件须用户明确同意；默认跳过已存在路径。

## 交付清单

- [ ] `AGENTS.md` + `docs/workflow/{progress,feature_list,HANDOFF}.md`
- [ ] 按需：`CLAUDE.md` / Cursor rules / `scripts/verify.py`
- [ ] `check_init.py` 验收 `OK`
- [ ] 已向用户说明下一步（填约定、装依赖、跑轻量基线）
