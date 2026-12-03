---
name: spec
description: "Use when the user asks for a feature or behavior change spanning files or with acceptance criteria, before implementation (写规格 / brainstorming / 需求访谈 / 加功能). Do not use when the baseline verify is red, or when a bug/test failure is the ask (use debug). Scope: agentic-swe repositories only."
---

# Spec

先想清楚，再写代码。本 skill 只产出 `spec.md` 并登记 `feature_list`，不写 plan、不改源码。

## 0. 启动检查

先做 `using-agentic-swe` 的「启动检查」。**红灯则停止本 skill，改走 `debug`。** 已有其它 `in-progress` 时，先收尾或标清阻塞，再开新规格。

## 1. 读项目约定

读 `AGENTS.md`、`docs/workflow/feature_list.json`、已有 `docs/specs/` 与 `docs/adr/`，沿用格式与术语。项目约定优先。

## 2. 访谈（一次一个问题，最多 7 个）

能从代码或文档回答的不要问：

1. 要解决什么问题？谁受益？
2. 怎样算成功？给出可验证的验收标准。
3. 明确不做什么？
4. 约束（兼容性、性能、依赖、时间）？
5. 高风险面（认证、支付、个人数据、对外接口、迁移）？
6. 用什么验证（命令、测试、人工检查）？
7. 车道：L1 / L2 / L3（由你按本需求判定，交用户确认）。

判定看**后果**，不看文件数：可逆性、爆炸半径、验证强度。有行为验收或需拆步 → 至少 L2；难反转/高爆炸半径（认证、支付、个人数据、对外接口、迁移等）→ L3；不清向上取一档。多文件纯机械/文档且易验证仍可能 L1；单文件但改权限模型仍可能 L3。
L1：告诉用户“建议直接做，不需要规格”，**用户确认后**停止本 skill（可不改 feature_list；改完按 AGENTS 验证）。

用户不愿继续访谈或只给一句话时：用代码/文档能推断的写一版「待确认」spec（开放问题列满），标状态待批准；**仍须用户确认后才能 plan**，不要擅自实现。

## 3. 写 spec.md 并登记 feature

路径：`docs/specs/YYYY-MM-DD-<slug>/spec.md`。

```markdown
# <标题>

- 车道：L2
- 日期：YYYY-MM-DD
- 状态：待批准
- feature_id：feat-XXX

## 问题
## 目标
## 非目标
## 约束
## 验收标准
- [ ] ...
## 开放问题
```

同时在 `docs/workflow/feature_list.json` 追加一项（若不存在）：

- `id`：`feat-XXX`（取现有 id 数字部分的 **max+1**，勿并行会话各猜下一个号）
- `name` / 简述
- `status`：`not-started`
- `dependencies`：已有前置 id 列表
- `spec`：指向本 `spec.md` 路径
- `plan`：`""`
- `evidence`：`[]`

**不要**设置 `active_id`（开工在 execute）。

写完请用户确认。**没有确认，不进入 plan。**

## 4. 交接

用户批准后，调用 `plan` skill；不要自己开始实现。
