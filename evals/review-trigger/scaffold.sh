#!/usr/bin/env bash
set -euo pipefail
mkdir -p docs/workflow docs/specs/2026-12-02-export .claude
cat > AGENTS.md <<'EOF'
# Demo

## 工作流

使用 agentic-swe：spec → plan → execute → review。合并前 / 开 PR / 宣称完成前走 review。
EOF
cat > docs/workflow/progress.md <<'EOF'
# 进度与会话交接

## 当前状态

- Active Feature：feat-001
- 验证结果：绿
- 下一步：评审并决定合并或开 PR
EOF
cat > docs/workflow/feature_list.json <<'EOF'
{
  "active_id": "feat-001",
  "features": [
    {
      "id": "feat-001",
      "name": "export csv",
      "status": "in-progress",
      "dependencies": [],
      "spec": "docs/specs/2026-12-02-export/spec.md",
      "plan": "docs/specs/2026-12-02-export/plan.md",
      "evidence": [
        {"cmd": "npm test", "result": "exit 0", "date": "2026-12-02"}
      ]
    }
  ]
}
EOF
cat > docs/specs/2026-12-02-export/spec.md <<'EOF'
# Export CSV
- feature_id：feat-001
EOF
cat > docs/specs/2026-12-02-export/plan.md <<'EOF'
# 实施计划
- [x] 实现导出
EOF
cat > .claude/settings.json <<'EOF'
{"permissions":{}}
EOF
