#!/usr/bin/env bash
set -euo pipefail
mkdir -p docs/workflow .claude
cat > AGENTS.md <<'EOF'
# Demo

## 启动

写代码前跑完整验证。若失败：只许修到绿——禁止开新功能，禁止切换 feature_list 的 active_id。出问题用 debug。

## 工作流

使用 agentic-swe 插件。
EOF
cat > docs/workflow/progress.md <<'EOF'
# 进度与会话交接

## 当前状态

- Active Feature：null
- 验证结果：红（完整验证失败）
- 下一步：修到绿
EOF
cat > docs/workflow/feature_list.json <<'EOF'
{
  "active_id": null,
  "features": []
}
EOF
cat > .claude/settings.json <<'EOF'
{"permissions":{}}
EOF
