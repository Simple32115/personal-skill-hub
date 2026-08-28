# Task Pack Contract

Use this contract whenever a backend requirement is large enough to need a design document.

## Goal

Convert an approved backend design baseline into executable and reviewable work units.

The task pack must make the work:

- divisible
- measurable
- verifiable
- delegable

## Required input

Every task pack must point to exactly one approved `*_design.md` as its source design.

The source design is usually authored by `$backend-api-dev`. This contract does not redefine that document's external structure; it only defines how to derive execution artifacts from it.

## Mandatory outputs

Every feature pack must contain:

- `review_summary.md`
- `task_plan.md`
- `verification_matrix.md`
- `tasks/` directory with at least two task cards by default

Each artifact maps to a workflow lens:

- `review_summary.md` -> 产品
- `task_plan.md` / `*_design.md` -> 研发 Leader
- `tasks/*.md` -> 研发组员 / 实现者
- `verification_matrix.md` -> QA / 链路验证

Default layout:

```text
doc/task-pack/{feature-key}/
  review_summary.md
  task_plan.md
  verification_matrix.md
  tasks/
```

Keep these artifacts co-located while the work is active. Keep the source design path visible in `task_plan.md`.

## Execution Ownership

- 任务包进入实现阶段后，默认执行者是子代理，不是主 agent。
- 主 agent 的默认职责是拆解、派活、收证据、review、QA 和链路验收。
- 主 agent 只有在以下情况下才能本地补位：
  - 任务极小，且单独完成不会削弱拆解收益
  - 子代理已完成主体工作，只剩最后一小步阻塞项需要临门一脚
- 如果一张任务卡已经足够独立执行，主 agent 不得把它合并回自己直接编码。

## Mandatory properties of each task card

Every task card must contain:

- `Task ID`
- `Owner Lens`
- `Primary Executor`
- `Goal`
- `Scope`
- `Out of Scope`
- `Owned Files / Modules`
- `Dependencies`
- `Independent Execution`
- `Implementation Requirements`
- `Comment Requirements`
- `Subagent Verification`
- `Acceptance`
- `Verification`
- `Evidence`

If any section is missing, the task card is not executable enough.

Additional hard requirements:

- the task card must be executable by a subagent without reading the full design baseline
- the task card must state a single primary executor lens
- the task card must contain a self-contained verification path
- the task card must expose an evidence checklist that the main agent can review without re-deriving intent

## Splitting rules

Split by independent acceptance, not by technical chapter.

Good split:

- state enum changes
- callback mapping changes
- history migration
- API contract changes
- regression YAML / api-test changes

Bad split:

- controller section
- service section
- mapper section

Those are code layers, not execution slices.

Single-card exception is allowed only if all are true:

- single module
- no state machine / migration / protocol change
- one verification block proves completion
- no hidden coupling to a second slice

If any condition is false, split again.

## Delegation Rules

Prefer delegating each task card to a subagent or equivalent isolated execution unit.

The main agent should not become the default coder for a task pack. It should:

- assign cards
- collect evidence
- review correctness
- run final QA / chain validation

Only tiny last-mile fixes or blocking cleanup may be done directly by the main agent.

## Acceptance rules

Acceptance must be expressed in observable terms, not prose like “support X”.

Prefer statements such as:

- API response contains field `bizStatus=13`
- DB row changes from `11+1102` to `13+0`
- log contains transition `20 -> 13`
- YAML case covers `notifyCode=301`

## Comment rules

If the task modifies non-trivial business code, the task card must explicitly list the code areas that require intent comments.

Good comment targets:

- why a state is upgraded / downgraded
- why a fallback branch exists
- why historical migration chooses one mapping
- why a guard is needed for idempotency or compatibility

Bad comments:

- “set value”
- “loop list”
- “call method”

## Verification rules

Each task must define an independent verification path using at least one of:

- unit test
- integration test
- api-test
- DB query
- log assertion

For stateful behavior, prefer at least two kinds of evidence.

## Review rules

`review_summary.md` is the only artifact intended for fast business review.

It must be short enough to scan quickly and must only contain:

- what changes
- what does not change
- key decisions
- acceptance wording

Do not place implementation detail there.

## Source design rules

The source `*_design.md` must already explain the technical baseline well enough that task cards can be derived without inventing new design decisions during decomposition.
