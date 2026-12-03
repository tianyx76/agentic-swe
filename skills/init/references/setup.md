# 安装（init）

## 项目级（默认）

```bash
python -I <本 skill 目录>/scripts/init.py --target <项目路径> [--apply] [--agents claude,cursor,agents,codex,all] [--with-verify] [--with-gitignore] [--trust-venv]
```

脚手架目录（插件根，非 skill 内）：`scaffold/{core,claude,cursor,verify,global}/`。

```
core/（始终）→ AGENTS.md、progress.md、feature_list.json、HANDOFF.md
claude/（--agents claude）→ CLAUDE.md、.claude/settings.json
cursor/（--agents cursor）→ .cursor/rules/...
verify/（--with-verify）→ scripts/verify.py
global/（--global）→ ~/.claude 层
可选 --with-gitignore → .gitignore
```

行为：

- 检测技术栈（写入 `AGENTS.md` 命令，不预置栈专属文件）：
  - Python（含 uv）/ Node（按 lockfile：npm/pnpm/yarn/bun）/ Go / Rust
  - Java（`pom.xml` → Maven；`build.gradle(.kts)` → Gradle）
  - PHP Composer / Ruby Bundler / .NET（`*.csproj` / `*.sln`）
  - 否则 `generic`（命令留空，须手工补全）
- 按栈填充 `AGENTS.md` 的 `{{PROJECT_NAME}}`、`{{INSTALL_CMD}}`、`{{TEST_CMD}}`、`{{LINT_CMD}}`、`{{TYPECHECK_CMD}}`、`{{VERIFY_CMD}}`、`{{DATE}}`。
- **验证真相源始终是 `AGENTS.md` 命令**；`--with-verify` 生成的脚本只是可选增强。
- `--agents`（别名 `--hosts`）选宿主适配层，不是 Claude 的 `agent:` frontmatter。
- 默认 `--agents agents`：只生成核心；先问用户再传 `--agents` / `--hosts`。
- 只有 `--agents claude` 才生成 `.claude/`；只有 `--with-verify` 才在 Claude settings 里接 Stop hook。
- 非 Claude 或不带 `--with-verify`：不写 hooks（有 settings 时只保留 permissions）。
- 只新建缺失文件；已存在的一律**保留**，不覆盖、不备份。已有指令文件由 `init` skill 的合并流程重写。
- 没有 `.gitignore` 时先问用户；确认后加 `--with-gitignore`。已有 `.gitignore` 保留，不碰。
- 已有 `scripts/verify.py` 且与模板不一致时，不把 hook 指向它。
- Python + `--with-verify` + 已存在 `.venv`：默认不接 hook；确认可信后加 `--trust-venv`。
- hook 命令使用 `python -I -S`：隔离环境变量并跳过 `site`。
- 默认只打印计划；确认后加 `--apply` 才写。
- Codex / 其它读 AGENTS 的宿主：只要核心文件契约，不需要 Claude 插件 API。
- 若仍有旧 `session-handoff.md`：迁移内容到 `docs/workflow/HANDOFF.md` 后删除旧文件（见 init skill「合并已有内容」）。

## 迁移旧版（只有 CLAUDE.md）

如果项目只有 `CLAUDE.md`、没有 `AGENTS.md`，`init` 会提示旧布局，但**不动旧文件**：

- `init --agents claude`：新建 `AGENTS.md` 与其他缺失文件，旧 `CLAUDE.md` 原样保留。
- 然后由 agent 读旧 `CLAUDE.md` 与模板，按“已有内容合并”重写。
- `--agents agents`：不会生成 `CLAUDE.md`；旧文件仍在，建议加 `--agents claude` 再合并。
- 不生成 `.bak`；重写前确认 git 干净，回滚靠 git。

## 全局级（可选）

```bash
python -I <本 skill 目录>/scripts/init.py --global --apply
```

写入：

- `~/.claude/CLAUDE.md`（不存在才写）
- `~/.claude/rules/{python,git,testing}.md`（不存在才写）
- `~/.claude/lessons.md`（不存在才写）

已存在的一律保留，不覆盖、不备份。

**不修改** `~/.claude/settings.json`；全局权限与 hooks 由用户自己决定。

## 初始化之后

1. 填 `AGENTS.md` 的 命令 / 约定 / 陷阱 / 决策。
2. 按栈安装依赖。
3. 运行 `AGENTS.md` 的「完整验证」确认基线干净；若已 `--with-verify`，可选再跑 `python -I scripts/verify.py`（不能替代 AGENTS）。
4. 如果项目还没有 git，先 `git init` 并做一次基线提交。

## 幂等

`init` 可以重复运行：只补缺失文件，已有内容一律不动。没有 `.bak`；回滚用 git。
