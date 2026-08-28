# 大版本多任务编排规范

## 触发场景

当一个版本需求过大，单个 AI 全栈流程难以稳定覆盖全部功能时，先建议进入多任务模式，而不是直接把所有代码一次性开发完。

建议拆任务的信号：

| 信号 | 说明 |
| --- | --- |
| 需求项数量多 | PRD 涉及多个相对独立业务能力、页面或链路 |
| 应用数量多 | 同时涉及多个后端、前端、批处理、消费者、低代码或数据任务 |
| 交互复杂 | 同时存在 REST/RPC/MQ/文件/SDK/数据库共享等多种交互 |
| 制品依赖多 | 多个应用之间存在 SDK、schema、jar、npm、镜像或生成物依赖 |
| 测试矩阵大 | 单一测试文档难以覆盖全部 PRD、链路、异常和回归 |
| 上下文过大 | 一次会话很难容纳完整 PRD、方案、代码上下文和验证证据 |
| 并行收益高 | 多个任务可由多人或多个 AI 会话并行开发 |

## 决策门禁

- 是否拆任务必须在全局 02 方案设计与任务拆解阶段判断。
- 如果判断建议拆任务，必须先产出 `02-task-splitting.md`，列出拆分原因、任务边界、依赖关系、全局对齐点、风险和建议目录结构。
- 进入多任务模式前必须提示用户确认；用户未确认前，不创建任务包、不进入子任务编码。
- 用户确认后，才建立 `task/` 目录和 `task_xx/` 子任务包。
- 用户只要求“领取/认领某个 task_xx”时，领取动作仅包含：创建 `development/<version>/task_xx/` 研发过程目录、将任务索引或任务 README 状态标记为“已领取”、可选产出第一步 `00-requirements-analysis.md`。不得一次性生成 `01-11` 阶段文件、SQL 占位文件、测试/接口/实施确认等空白占位文档；后续按 00 -> 01 -> 02 ... 标准流程逐阶段创建。

推荐提示语：

```text
当前版本需求较大，建议进入多任务模式：先按全局方案拆成多个可独立交付的 task_xx，每个子任务独立跑 00-11 流程并完成任务级测试；全部子任务完成后，再回到版本全局统一做集成测试、E2E、代码审查和交付收尾。请确认是否按此模式继续。
```

## 推荐目录

**重要约定**：PRD 需求任务目录与研发过程目录分离：
- `prd/` 目录：仅放 PRD 需求任务拆解（需求分析、任务拆分、版本级全局文档、任务概要）
- `development/` 目录：放研发过程文档（方案、契约、接口、SQL、实施确认、代码变更、测试、审查、收尾）

```text
prd/
  p0/
    v0.1.0/
      00-requirements-analysis.md      # 版本级需求分析
      01-requirements-details.md        # 版本级需求拆解
      02-solution-design.md             # 版本级方案设计
      02-task-splitting.md              # 版本级任务拆分
      03-contract-review.md            # 版本级契约审查
      04-test-cases.md                 # 版本级测试用例
      04-api-interface-docs.md          # 版本级接口文档
      task/
        README.md                       # 任务包索引
        task_00/
          README.md                     # 任务概要
          task-brief.md                # 任务brief
        task_01/
          README.md
          task-brief.md
        ...

development/
  p0/
    v0.1.0/
      task_00/
        00-requirements-analysis.md     # 继承版本级，可补充本任务差异
        01-requirements-details.md
        02-solution-design.md
        03-contract-review.md
        04-test-cases.md
        04-api-interface-docs.md
        05-implementation-readiness.md
        05-db-changes.sql
        06-producer-code-change.md
        07-consumer-code-change.md
        08-test-validation.md
        09-e2e-validation.md
        10-code-review.md
        11-summary.md
      task_01/
        ...
```

README 有既定目录时，以 README 为准，但必须保留”PRD 需求目录 + 研发过程目录”的分离层次关系。

## 子任务边界

子任务应满足：

| 维度 | 要求 |
| --- | --- |
| 目标 | 能独立说明业务目标、输入、输出和完成标准 |
| 范围 | 尽量围绕一条业务链路、一个能力域、一个页面组或一个服务能力 |
| 依赖 | 明确上游任务、下游任务、可并行任务和阻塞点 |
| 契约 | 能冻结本任务所需接口、事件、SDK、SQL 或配置边界 |
| 测试 | 能独立完成任务级测试验证 |
| 合并 | 能回填到版本级集成测试和 E2E 验证 |

避免拆分方式：

| 拆法 | 风险 |
| --- | --- |
| 只按“前端/后端”粗拆 | 容易丢业务闭环和契约一致性 |
| 只按应用粗拆 | 容易遗漏跨应用链路测试 |
| 把强依赖链路拆得过碎 | 子任务之间等待过多，联调成本高 |
| 把 mock 当成任务完成 | 容易造成版本统一测试时集中爆雷 |

## 子任务独立流程

每个 `task_xx` 都是一个小需求，必须独立执行：

1. `00-requirements-analysis.md`
2. `01-requirements-details.md`
3. `02-solution-design.md`
4. `03-contract-review.md`
5. `04-test-cases.md`
6. `04-api-interface-docs.md`
7. `05-implementation-readiness.md`
8. `05-db-changes.sql`
9. `06-producer-code-change.md`
10. `07-consumer-code-change.md`
11. `08-test-validation.md`
12. `09-e2e-validation.md`，不涉及时说明原因
13. `10-code-review.md`
14. `11-summary.md`

子任务可以复用全局 00/01/02/03 的结论，但必须在本任务文档中写清“继承自全局文档”的范围和差异。

## 全局对齐点

多任务模式下，全局流程不是暂停失效，而是承担版本总控：

| 全局产物 | 作用 |
| --- | --- |
| `01-requirements-details.md` | 版本需求基线，所有子任务必须映射需求 ID |
| `02-solution-design.md` | 版本架构、技术选型、应用拓扑和总依赖图 |
| `02-task-splitting.md` | 子任务边界、依赖、责任应用、并行计划和合并计划 |
| `03-contract-review.md` | 跨任务共享契约和全局兼容性审查 |
| `04-test-cases.md` | 版本级测试矩阵，标识哪些用例落到哪个子任务 |
| `04-api-interface-docs.md` | 版本级接口索引，避免不同子任务重复或冲突定义接口 |
| `05-implementation-readiness.md` | 版本级编码门禁、分支、SQL、制品和发布顺序 |

## 子任务完成后的版本合并

所有子任务完成后，必须回到全局版本流程：

| 步骤 | 要求 |
| --- | --- |
| 子任务汇总 | 收集每个 `task_xx/11-summary.md`、测试结果、E2E 结论、未完成项和 `MOCK_ALERT` |
| 需求覆盖合并 | 对照全局 `01-requirements-details.md`，确认每个需求 ID 至少被一个子任务实现和验证 |
| 契约合并 | 对照全局 `03-contract-review.md` 与 `04-api-interface-docs.md`，检查跨任务接口、事件、DTO、错误码是否冲突 |
| SQL 合并 | 按应用和数据库汇总各子任务 SQL，检查执行顺序、幂等性、重复 DDL/DML 和回滚风险 |
| 制品合并 | 汇总 jar/npm/wheel/镜像/schema/SDK 版本，确认消费方引用一致 |
| 版本集成测试 | 产出 `08-version-integration-validation.md`，验证跨子任务联动 |
| 版本 E2E | 产出 `09-version-e2e-validation.md`，验证版本级端到端主链路 |
| 版本审查和收尾 | 回填 `10-code-review.md`、`11-summary.md`，形成最终 PRD 完整性结论 |

## 多任务模式禁止项

- 不要在用户未确认前擅自进入多任务模式。
- 不要让子任务脱离全局需求基线、全局契约和全局测试矩阵。
- 不要把子任务测试通过等同于版本测试通过。
- 不要用 mock/stub 让子任务“看起来完成”，再在版本合并时隐去。
- 不要把强共享接口、DTO、错误码、SQL 或制品版本在多个子任务里各自定义。
