---
name: backend-code-review-dev
author: 王继群
version: 1.0.0
description: >
  面向通用后端代码审查与风险评估。用于用户提到代码审查、code review、CR、自审、
  变更检查、上线前审查、review 报告、后端 review 等场景。重点检查行为回归、接口
  契约漂移、数据一致性、安全边界、错误处理、可观察性、测试缺口与发布风险。
references:
  - file: references/review-workflow.md
    when: always
  - file: references/severity-model.md
    when: 需要判定问题严重程度或输出审查结论时
  - file: references/backend-review-checklist.md
    when: 审查后端代码改动时
  - file: references/report-template.md
    when: 用户需要审查报告或书面输出时
---

# Backend Code Review Dev

## 概述

这个 skill 用于独立的后端代码审查。它解决的问题不是“代码风格是否整齐”，而是“这批改动是否会带来行为回归、契约漂移、数据风险、安全问题、测试缺口或发布隐患”。

当用户只是要求 review、CR、自审、风险检查时，默认使用本 skill 输出 findings-first 的审查结论，而不是直接改代码。

## 适用与边界

- **适用**：代码 diff 审查、上线前后端风险检查、自审、评审报告、回归风险梳理。
- **不适用**：需求设计稿评审优先用 `$backend-api-dev`；线上故障排查、测试失败定位和修复优先用 `$backend-bugfix-dev`。

## 参考文件读取策略

| 文件 | 作用 | 何时读取 |
|---|---|---|
| [review-workflow.md](references/review-workflow.md) | 审查顺序与产出规则 | 始终读取 |
| [severity-model.md](references/severity-model.md) | 问题严重度分级与结论标准 | 需要判定问题严重程度或输出审查结论时 |
| [backend-review-checklist.md](references/backend-review-checklist.md) | 通用后端审查检查项 | 审查后端代码改动时 |
| [report-template.md](references/report-template.md) | 审查报告模板 | 用户需要审查报告或书面输出时 |

## 核心规则

1. **发现优先于摘要**。先列问题，再给结论；如果没有发现，也要明确说明并指出残余风险或测试缺口。
2. **审查行为，不审查个人风格**。优先关注运行时风险、行为回归、契约变化和长期维护成本，而不是可有可无的编码习惯。
3. **每条发现都要说明后果**。必须能回答：什么地方有问题、为什么有风险、可能造成什么后果、建议如何修。
4. **证据要能回到改动本身**。优先基于 diff、调用链、测试变化、配置变化和发布影响得出结论，不做脱离上下文的泛化指责。

## 工作流

### 1. 明确审查范围

优先识别：

- 是审查整条分支、单个 diff、单个文件还是一组核心文件
- 这次改动的目标是什么
- 有没有对应的设计、测试或发布文档可交叉验证

### 2. 先看行为面，再看实现面

先建立这次改动的行为清单：

- 改了哪些接口、状态、数据库、异步链路或外部依赖
- 是否改变了旧行为、旧数据、旧配置或旧发布链路
- 是否补了相应测试与发布动作

### 3. 用检查清单做风险扫描

按 `backend-review-checklist.md` 逐类检查：

- 契约与兼容性
- 数据一致性与状态流转
- 权限、租户与安全边界
- 错误处理、幂等与事务
- 异步、外部依赖与可观察性
- 测试、回滚与发布影响

### 4. 用严重度模型输出结论

按 `severity-model.md` 对问题分为：

- `阻断`
- `重要`
- `建议`

默认按严重度从高到低输出。

## 输出约定

- 如果发现问题，按“位置 -> 问题 -> 风险 -> 建议”输出。
- 如果用户要求 review 报告，按 `report-template.md` 组织完整结果。
- 如果没有发现问题，要明确写“未发现明确问题”，并补一句残余风险或测试空白，不要只给一句“LGTM”。

## 不要这样做

- 不要把设计阶段的问题混进代码审查里不加区分。
- 不要用“建议优化”掩盖真正阻断的问题。
- 不要因为改动量小就省略兼容性、发布风险或测试缺口检查。
- 不要在用户只要求 review 时直接改代码。
