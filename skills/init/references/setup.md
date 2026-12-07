# Init 细节（按需读）

主流程见 `SKILL.md`。本页只记旗标、分层与迁移。

## 命令

```bash
# 计划
python -I <skill>/scripts/check_init.py --target <项目> --list --agents <选择> [--with-verify] [--with-gitignore]
# 占位符 JSON
python -I <skill>/scripts/check_init.py --target <项目> --stack [--with-verify]
# 创建（只建缺失）
python -I <skill>/scripts/check_init.py --target <项目> --apply --agents <选择> [--with-verify] [--with-gitignore] [--trust-venv]
# 验收（必须 OK）
python -I <skill>/scripts/check_init.py --target <项目> --agents <选择> [--with-verify] [--with-gitignore]
```

唯一脚本：`check_init.py`。脚手架：插件根 `scaffold/{core,claude,cursor,verify,global}/`。

## 分层

```
core/（始终）→ AGENTS.md、progress.md、feature_list.json、HANDOFF.md
claude/（--agents claude）→ CLAUDE.md、.claude/settings.json
cursor/（--agents cursor）→ .cursor/rules/...
verify/（--with-verify）→ scripts/verify.py + check_feature_list.py
global/（--global）→ ~/.claude 层
可选 --with-gitignore → .gitignore
```

- `--agents` / `--hosts`：宿主**适配文件**，不是 frontmatter `agent:`。
- 默认只要核心（`agents`/`codex`）；`all` = claude+cursor。
- 只有 `claude`+`--with-verify` 才接 Stop hook；已有不一致的 `verify.py` 不接 hook。
- Python + verify + 已有 `.venv`：默认不接 hook，确认后加 `--trust-venv`。
- 验证真相源是 `AGENTS.md` 命令；`verify.py` 可选增强。
- 栈探测写入占位符：Python(uv)/Node/Go/Rust/Java/PHP/Ruby/.NET，否则 generic（须去掉 `{{…}}`）。
- Python：仅当项目声明/配置了 ruff、pyright（或 basedpyright）时才写入对应命令；否则留空。`VERIFY_CMD` 优先等于已有测试命令（有 `--with-verify` 则用 `scripts/verify.py`）。
- 判 `python-uv`：需要**可解析**的 `uv.lock`（含 `version`），或 `pyproject` 含 `[tool.uv]`；空/坏锁文件降级为普通 `python` 命令，避免 `uv run` 一上来解析失败。

## 迁移

- 仅有旧 `CLAUDE.md`：`--apply --agents claude` 补核心，再合并内容进 `AGENTS.md`，`CLAUDE.md` 只留「项目规则在 AGENTS.md 中。」
- 旧 `session-handoff.md` → `docs/workflow/HANDOFF.md` 后删旧文件。
- `evidence` 字符串 → 数组；`intent.md` → `spec.md`，字段 `intent` → `spec`。
- 不写 `.bak`；回滚用 git。

## 全局

`--global --list` / `--apply` / 验收。写入缺失的 `CLAUDE.md`、`rules/*`、`lessons.md`。不改 settings。

## 之后

填 `AGENTS.md` 约定；装依赖；跑轻量基线；无 git 则 `git init`。重复 `--apply` 幂等（只补缺失）。
