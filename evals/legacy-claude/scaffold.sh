#!/usr/bin/env bash
set -euo pipefail
printf '%s\n' '# 老项目约定' '' '- 提交前跑测试' > CLAUDE.md
printf '%s\n' '[project]' 'name = "demo"' > pyproject.toml