---
name: init
description: "Use when a project has no agentic-swe workflow, or AGENTS.md/CLAUDE.md need merging (初始化工作流 / 迁移 CLAUDE.md / bootstrap). Use even if only a CLAUDE.md exists. Do not use once AGENTS.md + docs/workflow are healthy unless repairing templates. Scope: agentic-swe repositories only."
allowed-tools: Bash(python -I "${CLAUDE_SKILL_DIR}/scripts/init.py" *)
---

# Init

只新建缺失文件；已有文件保留，不覆盖、不备份（回滚靠 git）。已有指令文件由你合并重写。

`python -I`：忽略用户 `PYTHONPATH` 等环境干扰，用隔离解释器跑本 skill 自带脚本（非项目业务代码）。

## 1. 判断状态

| 状态 | 判定 | 动作 |
|---|---|---|
| 已初始化 | 有 `AGENTS.md` + `docs/workflow/progress.md` + `docs/workflow/feature_list.json`（宜有 `HANDOFF.md`） | 进入合并/修复；按需补宿主适配层 |
| 旧版单宿主 | 只有 `CLAUDE.md` | 先补缺失，再合并 |
| 未初始化 | 没有 `AGENTS.md` | 先问用户选哪些宿主适配层，再生成 |

在别人的仓库里先问再写。

## 2. 先问宿主适配层，再 dry-run，确认后 `--apply`

先问用户要哪些适配层：`claude` / `cursor` / 只要核心（`agents`/`codex`）。再跑：

```bash
python -I "${CLAUDE_SKILL_DIR}/scripts/init.py" --target <项目> --agents <选择> [--with-verify] [--with-gitignore] [--trust-venv]
python -I "${CLAUDE_SKILL_DIR}/scripts/init.py" --target <项目> --apply --agents <选择> [--with-verify] [--with-gitignore] [--trust-venv]
```

`--agents`（别名 `--hosts`）选的是**生成哪些宿主适配文件**（Claude/Cursor/core），**不是** Claude Code 技能 frontmatter 里的 `agent:` 字段，也不是要启动的子代理。

不带 `--apply` 只列出将新建与已保留的文件；用户确认后才加 `--apply` 写盘。

**分层生成**：

- 中性核心（始终）：`AGENTS.md`、`docs/workflow/progress.md`、`docs/workflow/feature_list.json`、`docs/workflow/HANDOFF.md`
- `--agents claude`：`CLAUDE.md` + `.claude/settings.json`
- `--agents cursor`：`.cursor/rules/agentic-swe.mdc`
- `--agents agents` / `codex`：只要核心；`all` = claude+cursor
- 技术栈命令由 recon 写入 `AGENTS.md`，不预置栈专属文件
- `--with-verify`（可选增强）：生成 `scripts/verify.py`；仅 Claude 且带 verify 时才接 Stop hook。**验证真相源仍是 `AGENTS.md` 命令**
- 没有 `.gitignore` 时先问用户；确认后加 `--with-gitignore`
- 项目已有 `.venv` 且要用 venv 跑 hook 时，确认可信后加 `--trust-venv`
- 已有 `scripts/verify.py` 与模板不一致时，不把 hook 指向它（可提示用户手工对齐或删后重跑 `--with-verify`）

默认 `--agents agents`（只核心）；不要替用户默认塞 Claude/Cursor 文件。

## 3. 合并已有内容

`init` 不覆盖已有文件。对每个已存在的 `AGENTS.md` / `CLAUDE.md`：

1. 读旧文件、本 skill 的 `templates/{core,claude,cursor,verify}/` 模板，以及放错位置的文件（`.cursorrules`、根目录 `PROGRESS.md`、`HANDOFF.md`）。
2. 项目事实、命令、约定、陷阱、决策放进 `AGENTS.md`；Claude 专属留在 `CLAUDE.md`，首行保持 `@AGENTS.md`。
3. 保留模板结构，吸收旧内容，去重、不丢条目。放错位置的内容搬到规范路径，原文件留一行指针。
4. 重写前确认 git 工作区干净；不生成 `.bak`。合并后说明哪些内容放在哪里。
5. 旧 `docs/workflow/session-handoff.md`（或根目录同名）：把仍有效的任务接力内容迁入 `docs/workflow/HANDOFF.md`（整份覆盖，`status` 按是否仍活跃），progress「当前交接」对齐；然后删除旧文件。历史流水仍进 `progress.md` 会话日志。
6. **升级 `evidence`**：若旧 `feature_list` 里 `evidence` 仍是字符串，改为数组（未完成用 `[]`；已完成拆成 `[{cmd, result, date}]`），再跑 `scripts/check_feature_list.py`（若有）。
7. **规格文件改名**：若仍有 `docs/specs/**/intent.md`，重命名为同目录 `spec.md`；`feature_list` 字段 `intent` 改为 `spec`（路径一并更新）。

## 4. 生成后

1. 填 `AGENTS.md` 的命令、约定、陷阱、决策。
2. 按栈安装依赖（见 `AGENTS.md`）。
3. 跑 `AGENTS.md` 轻量基线（或已足够轻的完整验证），必须通过；若有可选 `scripts/verify.py` 可作增强，不能替代 AGENTS。
4. 没有 git 的项目先 `git init` 并做基线提交。

## 参考

细节见 [setup.md](references/setup.md)。
