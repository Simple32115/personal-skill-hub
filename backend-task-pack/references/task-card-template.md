# Task Card Template

## Task ID

`T01_example`

## Owner Lens

- 产品 / 研发 Leader / 研发组员 / QA
- 默认这张任务卡的主执行者是谁

## Goal

- 这张任务卡只完成什么

## Primary Executor

- `subagent`
- 只有满足主 agent 补位例外时，才写 `main-agent-only-exception`

## Scope

- In scope 1
- In scope 2

## Out of Scope

- Out of scope 1
- Out of scope 2

## Owned Files / Modules

- `path/or/module/A`
- `path/or/module/B`

## Dependencies

- upstream task or prerequisite

## Independent Execution

- 这张卡是否可以脱离其它卡独立执行
- 子代理需要先读哪些局部文件
- 不需要理解的全局背景是什么

## Implementation Requirements

- rule 1
- rule 2
- rule 3

## Comment Requirements

- 哪些代码段必须补意图注释
- 哪些分支如果没有注释，review 不通过

## Subagent Verification

- 这张卡由子代理如何自证完成
- 需要哪些单测 / api-test / SQL / 日志证据
- 主 agent 收到什么证据后可以 review

## Acceptance

- API:
- DB:
- Log:
- State / Enum:

## Verification

- command / test / api-test / SQL / log check

## Evidence

- what the implementer must provide back to reviewer
