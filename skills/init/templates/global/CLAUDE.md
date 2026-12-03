# 全局工作约定

## 流程路由

按改动规模选车道，开工前判定一次，不在中途反复升级；判定不清时向上取一档。

| 车道 | 适用 | 入口 |
|---|---|---|
| **L1 小改/bug** | 单文件、低风险、无接口变化 | 直接做；bug 先走 `agentic-swe:debug`；在 `execute` / `review` 里跑完整验证；`/commit` |
| **L2 功能** | 跨文件、有验收标准 | `agentic-swe:spec` → `agentic-swe:plan` → 批准 → `agentic-swe:execute` → `agentic-swe:review` |
| **L3 高风险** | 认证 / 支付 / 个人数据 / 对外接口 / 迁移 / 依赖大版本 | L2 + ADR + 回滚演练 + 手工审计 |

`/feature-dev` 不是入口，只是可选的代码库深挖工具；它消费 `agentic-swe:spec` 的产物，不重复写规格。
功能请求一律从 `agentic-swe:spec` 开始；不要直接跳到实现。

## 审查路由

| 场景 | 用 |
|---|---|
| 快速自检 | `/code-review` |
| 提交前正式评审 | `agentic-swe:review`（再补 `/review-pr`） |
| 安全专项 | `/security-review` |
| 自动护栏 | security-guidance hooks |

## 完成定义

声称"完成 / 修好 / 通过"之前，必须在 `execute` / `review` 里跑完整验证并贴出命令与输出。没有证据不算完成。
同一变更须改齐：实现、测试、注释、文档，以及受影响的配置 / CI / 模板 / 示例 / 评测；只改实现源文件不算完成（与语言无关）。

## 代码与文档

- 注释、docstring、文档、提交正文默认中文；标识符、命令、API 名保持英文。
- 语言与风格跟项目栈走（见项目 `AGENTS.md` / 规则）；依赖装进项目本地环境，不装全局。
- 提交：Conventional Commits，例如 `feat(parser): 支持空输入`。
- 禁止提交：密钥、`.env`、凭据、大二进制。

## 记忆维护

- `CLAUDE.md` 不超过 200 行；只写读代码读不出来的事实。
- 同一个错误犯第二次 → 记入 `docs/workflow/progress.md` 的会话日志，每周手工合并进规则。
- 规则细节见 `~/.claude/rules/python.md`、`~/.claude/rules/git.md`、`~/.claude/rules/testing.md`。
- 项目自己的 `CLAUDE.md` 优先于本文件。