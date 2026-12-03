# Git 规则

- 提交信息用 Conventional Commits：`feat|fix|refactor|test|docs|chore(scope): 中文描述`。
- 一个提交只做一件事；重构与行为变更分开。
- 分支命名 `feat/<slug>`、`fix/<slug>`。
- 单个 PR 改动不超过 400 行；超了就拆。
- 合并前必须通过完整验证（`execute` / `review` 内）。
- 不 force push 已共享的分支。
- 不提交密钥、`.env`、凭据、大二进制。