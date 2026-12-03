# 安装（init）

智能体按 `SKILL.md` 从脚手架落盘；`check_init.py` 只验收。

## 脚手架与检查

```bash
# 计划（给用户确认）
python -I <本 skill 目录>/scripts/check_init.py --target <项目> --list --agents <选择> [--with-verify] [--with-gitignore]
# 占位符建议（JSON）
python -I <本 skill 目录>/scripts/check_init.py --target <项目> --stack [--with-verify]

# 验收（落盘后必须绿灯）
python -I <本 skill 目录>/scripts/check_init.py --target <项目> --agents <选择> [--with-verify] [--with-gitignore]
```

脚本分工：`check_init.py`（门禁）+ `scaffold_lib.py`（契约库）+ `init.py`（仅测试/紧急机械落盘）。

脚手架（插件根，非 skill 内）：`scaffold/{core,claude,cursor,verify,global}/`。

```
core/（始终）→ AGENTS.md、progress.md、feature_list.json、HANDOFF.md
claude/（--agents claude）→ CLAUDE.md、.claude/settings.json
cursor/（--agents cursor）→ .cursor/rules/...
verify/（--with-verify）→ scripts/verify.py
global/（--global）→ ~/.claude 层
可选 --with-gitignore → .gitignore
```

行为约定：

- 检测技术栈（写入 `AGENTS.md` 命令，不预置栈专属文件）：
  - Python（含 uv）/ Node（按 lockfile：npm/pnpm/yarn/bun）/ Go / Rust
  - Java（`pom.xml` → Maven；`build.gradle(.kts)` → Gradle）
  - PHP Composer / Ruby Bundler / .NET（`*.csproj` / `*.sln`）
  - 否则 `generic`（命令可空，但必须去掉 `{{…}}` 占位符）
- 填充 `AGENTS.md`：`{{PROJECT_NAME}}`、`{{INSTALL_CMD}}`、`{{TEST_CMD}}`、`{{LINT_CMD}}`、`{{TYPECHECK_CMD}}`、`{{VERIFY_CMD}}`、`{{DATE}}`。
- **验证真相源始终是 `AGENTS.md` 命令**；`--with-verify` 脚本只是可选增强。
- `--agents`（别名 `--hosts`）选宿主适配层，不是 Claude 的 `agent:` frontmatter。
- 默认只要核心；先问用户再选层。
- 只有 `claude` 才生成 `.claude/`；只有同时 `claude` + `--with-verify` 才接 Stop hook。
- 只新建缺失文件；已存在一律保留。
- 没有 `.gitignore` 时先问用户；确认后再生成。
- 已有 `scripts/verify.py` 且与模板不一致时，不把 hook 指向它。
- Python + verify + 已存在 `.venv`：默认不接 hook；确认可信后再接。
- Codex / 其它读 AGENTS 的宿主：只要核心文件契约。

`scripts/init.py`：**仅 pytest / 紧急机械落盘**；日常 init 不要跑它。

## 迁移旧版（只有 CLAUDE.md）

- 补齐缺失核心文件后，把旧内容并入 `AGENTS.md`，再把 `CLAUDE.md` 改成 `@AGENTS.md` 导入层。
- 不生成 `.bak`；回滚靠 git。
- 合并后再跑 `check_init.py`。

## 全局级

```bash
python -I <本 skill 目录>/scripts/check_init.py --global --list
# 智能体写入缺失文件后：
python -I <本 skill 目录>/scripts/check_init.py --global
```

写入（若不存在）：`CLAUDE.md`、`rules/{python,git,testing}.md`、`lessons.md`。  
**不修改** `~/.claude/settings.json`。

## 初始化之后

1. 填 `AGENTS.md` 的命令 / 约定 / 陷阱 / 决策。
2. 按栈安装依赖。
3. 跑轻量基线；完整验证命令须可日常跑。
4. 若无 git：`git init` + 基线提交。

## 幂等

重复 init：只补缺失；检查脚本对已完整布局应仍为 OK。
