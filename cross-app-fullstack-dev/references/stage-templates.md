# 阶段产物模板索引

## 使用原则

- 每个阶段使用一个固定模板文件，统一维护在 `references/templates/`。
- 模板是落盘文档的结构基线，默认不要临场改标题和表格字段；如需裁剪，保留标题并写“无 / 不涉及 / 待确认”。
- 所有阶段产物默认落在同一个需求目录下，例如 `spec/features/<feature-slug>/` 或 README 指定的同一版本目录。
- 第一阶段不再单独落到 `prd/`，而是落到同一目录的 `00-requirements-analysis.md`；原始素材可放同目录 `sources/`。
- 文档尽量用表格承载明细，减少不同模型和客户端生成格式的差异。

## 模板清单

| 阶段 | 名称 | 模板文件 | 默认落盘文件 |
| --- | --- | --- | --- |
| 00 | PRD 需求分析与理解 | [templates/00-requirements-analysis.md](templates/00-requirements-analysis.md) | `development/<version>/task_xx/00-requirements-analysis.md` |
| 01 | 需求拆解 | [templates/01-requirements-details.md](templates/01-requirements-details.md) | `development/<version>/task_xx/01-requirements-details.md` |
| 02 | 方案设计与任务拆解 | [templates/02-solution-design.md](templates/02-solution-design.md) | `development/<version>/task_xx/02-solution-design.md` |
| 02 Task | 多任务拆分建议 | [templates/02-task-splitting.md](templates/02-task-splitting.md) | `prd/<version>/02-task-splitting.md`（全局） |
| 03 | Contract Review | [templates/03-contract-review.md](templates/03-contract-review.md) | `development/<version>/task_xx/03-contract-review.md` |
| 04 | 测试用例设计 | [templates/04-test-cases.md](templates/04-test-cases.md) | `development/<version>/task_xx/04-test-cases.md` |
| 04 API | 分应用接口文档 | [templates/04-api-interface-docs.md](templates/04-api-interface-docs.md) | `development/<version>/task_xx/04-api-interface-docs.md` |
| 05 | 实施确认 / 编码准备 | [templates/05-implementation-readiness.md](templates/05-implementation-readiness.md) | `development/<version>/task_xx/05-implementation-readiness.md` |
| 05 SQL | 数据库变更 | [templates/05-db-changes.sql](templates/05-db-changes.sql) | `development/<version>/task_xx/05-db-changes.sql` |
| 06 | 契约生产方 / 后端开发记录 | [templates/06-producer-code-change.md](templates/06-producer-code-change.md) | `development/<version>/task_xx/06-producer-code-change.md` |
| 07 | 消费方 / 前端开发记录 | [templates/07-consumer-code-change.md](templates/07-consumer-code-change.md) | `development/<version>/task_xx/07-consumer-code-change.md` |
| 08 | 测试验证 | [templates/08-test-validation.md](templates/08-test-validation.md) | `development/<version>/task_xx/08-test-validation.md` |
| 08 Version | 版本集成测试验证 | [templates/08-version-integration-validation.md](templates/08-version-integration-validation.md) | `development/<version>/08-version-integration-validation.md` |
| 09 | E2E / 联调验证 | [templates/09-e2e-validation.md](templates/09-e2e-validation.md) | `development/<version>/task_xx/09-e2e-validation.md` |
| 09 Version | 版本 E2E 验证 | [templates/09-version-e2e-validation.md](templates/09-version-e2e-validation.md) | `development/<version>/09-version-e2e-validation.md` |
| 10 | 代码审查 | [templates/10-code-review.md](templates/10-code-review.md) | `development/<version>/task_xx/10-code-review.md` |
| 11 | 交付收尾 | [templates/11-summary.md](templates/11-summary.md) | `development/<version>/task_xx/11-summary.md` |
| Task README | 多任务目录索引 | [templates/task-readme.md](templates/task-readme.md) | `prd/<version>/task/README.md` |
| Task Brief | 子任务说明 | [templates/task-brief.md](templates/task-brief.md) | `prd/<version>/task/task_xx/task-brief.md` |
| Fix | 缺陷修复闭环 | [templates/fix-bugfix.md](templates/fix-bugfix.md) | `development/<version>/fixes/<fix-slug>/fix-bugfix.md` |

## 通用工程护栏要求

- 编码、测试和审查阶段需要读取 `references/general-engineering-guardrails.md`，但它只作为不冲突的总体推荐规则。
- 如果应用命中专属 skill、项目 README 或既有架构已有更具体要求，以更具体要求为准。
- 阶段文档中的自查结论应覆盖：是否虚构依赖/字段/接口、是否存在敏感日志、是否存在循环内 DB/API/IO、是否夹带无关改动、是否存在未标记 mock/stub/临时替代。

## 工时估算要求

- 任务拆解完成后，必须在 `02-solution-design.md` 的“任务优先级与工时估算”中给出人工开发人天。
- 人天估算按“人工开发”口径，不把 AI 提效直接折算进去；可另列 AI 协作建议。
- 估算粒度至少到“应用 + 任务”级别，跨应用联调、Contract Review 修订、测试和回归要单独列项。

## 多任务拆分要求

- 02 方案设计阶段必须评估是否需要多任务模式。
- 建议拆任务时，先使用 `templates/02-task-splitting.md` 产出 `02-task-splitting.md`，再请求用户确认。
- 用户确认后，使用 `templates/task-readme.md` 创建 `task/README.md`，并为每个 `task_xx` 使用 `templates/task-brief.md` 创建任务说明。
- 每个 `task_xx` 必须独立跑 00-11 阶段；子任务完成后，版本全局还要统一做集成测试、E2E、代码审查和交付收尾。
- 如果用户只是要求领取/认领已有 `task_xx`，不要套用本文件批量生成阶段模板；只创建研发目录、更新已领取状态，最多按 `templates/00-requirements-analysis.md` 产出第一步需求分析。

## 测试用例要求

- 编码前必须基于 `00-requirements-analysis.md`、`01-requirements-details.md`、`02-solution-design.md`、`03-contract-review.md` 生成 `04-test-cases.md`。
- 测试用例用于验证 PRD 和需求拆解是否被完整实现；每条需求至少有一条正向或负向用例覆盖。
- 后续 `08-test-validation.md` 和 `09-e2e-validation.md` 必须逐条引用 `04-test-cases.md` 的用例编号并回填执行结果。

## 分应用接口文档要求

- 编码前必须基于 `02-solution-design.md`、`03-contract-review.md` 和 `04-test-cases.md` 生成 `04-api-interface-docs.md`。
- 该文档必须逐应用列出接口路径、请求参数、返回参数、错误码、权限/租户、分页/排序/筛选、幂等/重试、样例和消费方。
- 生产方和消费方编码必须严格遵守该文档；接口字段、路径、错误码或交互方式变化时，先回填文档并让用户重新确认。
- 任何 mock、stub、临时替代、降级实现或未覆盖 PRD 场景必须在文档中以 `MOCK_ALERT` 标记，不能静默隐藏。
