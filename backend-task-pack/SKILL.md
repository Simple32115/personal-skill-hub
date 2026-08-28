---
name: backend-task-pack
author: Sky Huang
version: 1.0.0
description: Create the internal execution pack for Spring Boot / MyBatis-Plus backend work from an approved design baseline. Use when Codex needs to decompose a reviewed `*_design.md` into task plans, task cards, delegation boundaries, verification matrices, and evidence requirements before coding, especially for standard CRUD beyond trivial edits, new tables, states, callbacks, async flows, migrations, protocol changes, or cross-module work.
---

# Backend Task Pack

## Role

把**已确认的设计文档**收口成内部执行 pack。它服务的是研发执行，不是对外沟通。

这个 skill 只负责：

- 从已批准的 `*_design.md` 提取执行切片
- 固化任务卡边界、验收、验证和证据要求
- 为子代理 / 工程师执行提供稳定合同

这个 skill **不负责定义对外设计文档长什么样**。外部设计基线由 `$backend-api-dev` 产出。

## Feature-Pack Layout

默认目录如下；若仓库已有等价规范，复用现有规范：

```text
doc/
└── task-pack/
    └── {feature-key}/
        ├── review_summary.md
        ├── task_plan.md
        ├── verification_matrix.md
        └── tasks/
            ├── T01_xxx.md
            ├── T02_xxx.md
            └── ...
```

补充规则：

- `feature-key` 表示业务切片，不要用 `controller-service-mapper` 这种代码层名。
- `task_plan.md` 必须显式指向唯一一份源设计文档路径。
- task-pack 默认放在 `项目根目录/doc/task-pack/`；不要拿它替代外部设计文档目录。

## Execution Policy

- 默认由子代理执行任务卡，主 agent 不直接承担整包编码。
- 主 agent 只负责派活、收证据、code review、QA 判断和链路把关。
- 只有两类情况允许主 agent 本地补位：
  - 任务极小，且补位不会破坏任务边界或验证独立性
  - 子代理已完成主体工作，但卡在最后一小步阻塞项，需要临门一脚收口
- 只要任务包进入实现阶段，主 agent 默认先拆任务、再派子代理、再收证据，不把“自己直接写完”作为默认路径。

## Workflow

### 1. Confirm the source design first

先确认存在一份已稳定的 `*_design.md`，通常由 `$backend-api-dev` 产出。

如果缺少这份设计文档，或文档还没有回答关键边界，就不要直接拆任务包；先回到 `$backend-api-dev` 补设计基线。

用 [design-input-checklist.md](references/design-input-checklist.md) 检查输入设计是否足够稳定。

### 2. Extract internal execution slices

有了源设计文档后，再生成内部 pack：

- `review_summary.md`：给产品 / owner 快速复核的短摘要
- `task_plan.md`：执行顺序、依赖和 source design
- `verification_matrix.md`：链路级验证口径
- `tasks/Txx_*.md`：可独立执行的任务卡

### 3. Mandatory task-pack phase

只有在需要进入执行、委派、联调、排期、交接或 QA 收口时，才生成 task-pack。

Use [task-pack-contract.md](references/task-pack-contract.md) as the governing rule set.

最少产物：

- `review_summary.md`
- `task_plan.md`
- `verification_matrix.md`
- `tasks/T01_*.md`
- `tasks/T02_*.md`

Use the templates in:

- [review-summary-template.md](references/review-summary-template.md)
- [task-card-template.md](references/task-card-template.md)
- [verification-matrix-template.md](references/verification-matrix-template.md)

### 4. Split by executable slices, not by document chapter

Each task card must satisfy all of the following:

- solve one main problem
- have explicit in-scope and out-of-scope boundaries
- state which workflow lens primarily owns the card
- name the owned files/modules
- define acceptance in API / DB / log / state terms
- define verification steps that can run independently
- define comment requirements when the code is non-trivial

默认至少拆成 2 张任务卡。只有同时满足以下条件时，才允许单卡例外：

- 单模块
- 无新状态 / 无迁移 / 无协议变更
- 一组验证步骤就能完整证明完成
- 不存在隐藏耦合切片

如果一张卡不能独立验证，就继续拆。

### 5. Execute only against task cards

When implementing, treat task cards as the execution contract. Do not use the full design baseline as the day-to-day coding prompt unless you are resolving a design conflict.

Implementation must follow this order:

1. 主 agent 先确认任务卡是否足够独立执行
2. 主 agent 派子代理按任务卡实现
3. 主 agent 收证据并做 review / QA
4. 只有在“极小任务”或“最后一脚阻塞”时，主 agent 才本地补位

Do not silently switch to direct coding when the task is already decomposed enough for subagent execution.

### 6. Keep one source of truth per layer

- business approval comes from `评审摘要`
- technical intent comes from `设计基线`
- execution scope comes from `开发任务包`

Do not let the same decision be described differently across these three layers.

### 7. Keep code reviewable

If a task introduces non-trivial implementation, the task card must explicitly state which code blocks require intent comments, especially status transitions, callback mapping, migration correction, compatibility fallback, and idempotent guards.

## Output Rules

### Required outputs for design-bearing work

对内执行包默认输出：

1. `review_summary.md`
2. `task_plan.md`
3. `verification_matrix.md`
4. `tasks/`

不要把 task-pack 当成对外设计文档本身。

Keep role mapping visible:

- `review_summary.md` -> 产品 / owner 快速复核
- `task_plan.md` -> 研发 Leader
- `tasks/` -> 研发组员 / 实现者
- `verification_matrix.md` -> QA / 链路验证

## Main Agent Role

The main agent is the workflow owner, not the default implementer.

Its responsibilities are:

- decompose requirements into task cards
- assign cards to subagents or equivalent execution units
- review delivered evidence
- perform final QA / chain validation
- only patch tiny last-mile blockers when necessary

If a task requires substantial code edits, the main agent must prefer delegation over self-implementation.

## Decision Rules

### When a task must be split

Split automatically if any of the following is true:

- touches new table / migration
- touches state machine or callback mapping
- touches async job / MQ / scheduler
- touches 2+ modules with separate ownership
- touches protocol or compatibility behavior
- needs phased rollout or historical migration

### When a task may stay combined

Keep it combined only if all are true, and you explicitly document why single-card execution is still independently verifiable:

- single module
- no new state or migration
- acceptance can be proven in one verification block
- no hidden coupling to another slice

## Validation

`scripts/` 指的是本 skill 自带工具目录，不是目标项目仓库里的 `scripts/`。
默认按**当前 skill 根目录**解析。这里的 skill 根目录，就是这份 `SKILL.md` 所在目录。

因此：

- `scripts/init_task_pack.py`
- `scripts/check_task_pack.py`

如果目标项目里没有同名脚本，这是正常情况，不要因此报错或要求用户补工具。
如果需要在 shell 里执行，先把相对路径解析到当前 skill 根目录，再执行；不要把它当成项目仓库路径，也不要硬编码作者本机绝对路径。

Before finishing, run:

1. `scripts/init_task_pack.py <doc/task-pack> --feature-key <key> --source-design <path/to/module_feature_design.md>` to scaffold
2. `scripts/check_task_pack.py <task-pack-dir>` to validate structure and required sections
3. `scripts/check_task_pack.py <task-pack-dir> --strict-order` if task dependency order matters
4. `scripts/check_task_pack.py <task-pack-dir> --allow-single-task` only for the documented single-card exception

Use the bundled `init_task_pack.py` under this skill when you want deterministic scaffolding instead of rewriting the same files manually.

## Integration with backend-api-dev

When `$backend-api-dev` is active and the request needs execution planning or task decomposition after the design baseline is stable, switch to this workflow.

That means:

- use the `*_design.md` produced by `$backend-api-dev` as source design
- do not redefine the external design document structure here
- do not start direct coding from a raw design baseline if execution still lacks task boundaries

Pure external design output can stay in `$backend-api-dev` without invoking this skill. Light changes also stay there.
