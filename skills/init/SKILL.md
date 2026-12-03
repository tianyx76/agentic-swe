---
name: init
description: "Use when a project has no agentic-swe workflow, or AGENTS.md/CLAUDE.md need merging (初始化工作流 / 迁移 CLAUDE.md / bootstrap). Use even if only a CLAUDE.md exists. Do not use once AGENTS.md + docs/workflow are healthy unless repairing templates. Scope: agentic-swe repositories only."
allowed-tools: Bash(python -I "${CLAUDE_SKILL_DIR}/scripts/check_init.py" *)
---

# Init

**由你（智能体）落盘**；确定性脚本只做验收，不替你拷文件。

规则：只新建缺失文件；已有文件保留，不覆盖、不备份（回滚靠 git）。已有指令文件由你合并重写。

脚手架在插件根：`${CLAUDE_SKILL_DIR}/../../scaffold/`（即 `scaffold/{core,claude,cursor,verify,global}/`）。

`python -I`：忽略用户 `PYTHONPATH` 等环境干扰，用隔离解释器跑本 skill 自带**检查**脚本。

## 1. 判断状态

| 状态 | 判定 | 动作 |
|---|---|---|
| 已初始化 | 有 `AGENTS.md` + `docs/workflow/progress.md` + `docs/workflow/feature_list.json`（宜有 `HANDOFF.md`） | 进入合并/修复；按需补宿主适配层 |
| 旧版单宿主 | 只有 `CLAUDE.md` | 先补缺失，再合并 |
| 未初始化 | 没有 `AGENTS.md` | 先问用户选哪些宿主适配层，再生成 |

在别人的仓库里先问再写。

## 2. 问清选项 → 列出计划 → 用户确认 → 你落盘 → 检查门禁

先问用户要哪些适配层：`claude` / `cursor` / 只要核心（`agents`/`codex`）。以及是否 `--with-verify`、是否生成 `.gitignore`。

默认只要核心（`agents`）；**不要**替用户默认塞 Claude/Cursor 文件。

`--agents` / `--hosts` 选的是**生成哪些宿主适配文件**，不是 Claude frontmatter 的 `agent:`，也不是子代理。

### 2.1 列出将创建的文件 + 占位符建议

```bash
python -I "${CLAUDE_SKILL_DIR}/scripts/check_init.py" --target <项目> --list --agents <选择> [--with-verify] [--with-gitignore]
python -I "${CLAUDE_SKILL_DIR}/scripts/check_init.py" --target <项目> --stack [--with-verify]
```

`--list` 输出 `相对路径<TAB>层名`（并打印 `scaffold=` 根路径）。`--stack` 输出 JSON 占位符建议。把清单给用户确认；未确认前不要写盘。

### 2.2 你落盘（禁止对本脚本加 `--apply` 做日常初始化）

对清单中**尚不存在**的路径：

1. 从对应 `scaffold/<层>/` 读模板（路径 = scaffold 根 + 层 + 相对路径）。
2. 用 `--stack` 的值替换 `AGENTS.md` 占位符（generic 命令可空，但须去掉所有 `{{…}}`）。
3. 写入目标路径。已存在 → **跳过**。
4. `--agents claude` 且无 `--with-verify`：写入的 `.claude/settings.json` **不要**含 Stop hook（可只留 permissions）。
5. 已有 `scripts/verify.py` 与模板不一致时：不要把 hook 指过去。
6. 已有 `.venv` 且要用其跑 hook：先征得 `--trust-venv` 等价确认。

分层对照：

- 核心：`AGENTS.md`、`docs/workflow/{progress,feature_list,HANDOFF}.md`
- `claude`：`CLAUDE.md`（首行 `@AGENTS.md`）+ `.claude/settings.json`
- `cursor`：`.cursor/rules/agentic-swe.mdc`
- `with-verify`：`scripts/verify.py`、`scripts/check_feature_list.py`
- `with-gitignore`：根 `.gitignore`（仅当项目还没有时）

细节与栈探测见 [setup.md](references/setup.md)。

### 2.3 检查门禁（必须）

落盘或合并后**必须**跑通：

```bash
python -I "${CLAUDE_SKILL_DIR}/scripts/check_init.py" --target <项目> --agents <选择> [--with-verify] [--with-gitignore]
```

失败则按 stderr 补齐/改占位符，再跑直到 `OK`。没有 check 绿灯，不准宣称 init 完成。

全局层：`--global --list` / `--global`（写入 `~/.claude` 或 `CLAUDE_CONFIG_DIR`）。

## 3. 合并已有内容

对每个已存在的 `AGENTS.md` / `CLAUDE.md`：

1. 读旧文件、`scaffold/{core,claude,cursor,verify}/`，以及放错位置的文件（`.cursorrules`、根目录 `PROGRESS.md`、`HANDOFF.md`）。
2. 项目事实、命令、约定、陷阱、决策放进 `AGENTS.md`；Claude 专属留在 `CLAUDE.md`，首行保持 `@AGENTS.md`。
3. 保留模板结构，吸收旧内容，去重、不丢条目。放错位置的内容搬到规范路径，原文件留一行指针。
4. 重写前确认 git 工作区干净；不生成 `.bak`。
5. 旧 `session-handoff.md` → 迁入 `docs/workflow/HANDOFF.md` 后删除旧文件。
6. **升级 `evidence`**：字符串改为数组；再跑项目内 `scripts/check_feature_list.py`（若有）。
7. **规格改名**：`intent.md` → `spec.md`；`feature_list` 字段 `intent` → `spec`。
8. 合并后再跑 **§2.3 检查门禁**。

## 4. 生成后

1. 填 `AGENTS.md` 的命令、约定、陷阱、决策（占位符必须已清空）。
2. 按栈安装依赖。
3. 跑 `AGENTS.md` 轻量基线；可选 `scripts/verify.py` 不能替代 AGENTS。
4. 没有 git 的项目先 `git init` 并做基线提交。
