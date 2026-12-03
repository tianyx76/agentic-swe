#!/usr/bin/env bash
set -euo pipefail
mkdir -p docs/workflow .claude
cat > AGENTS.md <<'EOF'
# Demo

## 工作流

使用 agentic-swe 插件。
- 需求从 spec 开始，不要直接写实现。
- 出问题用 debug。
- 声称完成前必须 verify。
EOF
cat > docs/workflow/progress.md <<'EOF'
# 进度

- 当前目标：演示
EOF
cat > .claude/settings.json <<'EOF'
{"permissions":{}}
EOF