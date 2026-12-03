#!/usr/bin/env bash
set -euo pipefail
mkdir -p docs/workflow .claude
cat > AGENTS.md <<'EOF'
# Demo

## 工作流

使用 agentic-swe。不确定用哪个技能时先 using-agentic-swe；从 progress 与 feature_list 接着干。
EOF
cat > docs/workflow/progress.md <<'EOF'
# 进度与会话交接

## 当前状态

- Active Feature：feat-001
- 验证结果：绿
- 下一步：继续 execute 任务 2
EOF
cat > docs/workflow/feature_list.json <<'EOF'
{
  "active_id": "feat-001",
  "features": [
    {
      "id": "feat-001",
      "name": "export",
      "status": "in-progress",
      "dependencies": [],
      "spec": "",
      "plan": "",
      "evidence": []
    }
  ]
}
EOF
cat > .claude/settings.json <<'EOF'
{"permissions":{}}
EOF
