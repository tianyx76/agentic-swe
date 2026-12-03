@AGENTS.md

# Claude Code

项目规则以 `AGENTS.md` 为准。本文件只补 Claude Code 机制：

- 技能：`agentic-swe:using-agentic-swe|init|spec|plan|execute|debug|review`（入口与路由：`using-agentic-swe`）
- Hooks / 权限：见 `.claude/settings.json`（Stop 仅在 `--with-verify` 时接入快门禁 `scripts/verify.py`，失败 exit 2 会拦住结束）；勿用 Bash 绕过 deny
- 路径细则：`.claude/rules/`；长流程用 skill，不写进本文件
- 多文件改动优先 plan mode；评审用新会话或子 agent（实现者不自批）
