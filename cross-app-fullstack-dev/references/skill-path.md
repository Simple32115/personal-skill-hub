# 跨应用全栈主执行路径

## 使用原则

- 先读当前工作区 `README.md`，再套用本路径。README 明确的目录和命名优先于本文件。
- 每一步都要同时考虑前端、后端、管理端、SaaS 侧、服务间调用、数据库、权限、租户、测试和发布影响。
- 多语言、多框架、多交互方式系统必须先建立应用技术栈画像、交互契约矩阵和依赖拓扑，再进入编码。
- 每一步产物都是下一步输入；进入下一步前先确认上一阶段文档存在且内容可用。
- **强制用户确认约束（任何模型和客户端均不得自动跳步）**：无论是 AI 模型、CLI 客户端、IDE 插件还是其他任何形式的 Agent/Assistant，**任何情况下都不能自作主张自动进入下一阶段或自动执行用户未明确授权的操作**。每次阶段产出完成后，必须暂停并向用户明确提示等待确认；用户回复 `1` 或明确确认后，才能继续下一阶段。
- 每个阶段结束后汇报结论、风险、产物路径，并提示：`回复 1 继续下一阶段，或直接反馈需要调整的内容。`
- 进入代码开发是强门禁：需要用户明确确认测试用例、分应用接口文档和实施确认包，不能仅凭普通 `1` 自动开始编码。
- 编码阶段必须持续对照 PRD、需求分析、需求拆解、方案设计、Contract Review、测试用例、分应用接口文档和实施确认包；不得凭记忆新增/删减接口字段或漏实现 PRD 场景。
- 禁止静默 mock、stub、临时替代或裁剪场景；确需临时 mock 时必须输出 `MOCK_ALERT` 清单，说明影响范围、原因、替换计划、责任应用和用户确认状态。
- 多应用编码按依赖优先级逐应用推进，每完成一个应用的代码、测试和变更说明即暂停，等待用户 check 后再继续下一个应用。
- 大版本或复杂需求在 02 阶段必须评估是否需要拆成多个 `task_xx`；建议拆分时，先产出 `02-task-splitting.md` 并等待用户明确确认，确认后才进入多任务模式。

## 阶段总览

| 阶段 | 名称 | 推荐 skill | 主要输入 | 主要输出 | 默认落盘 |
| --- | --- | --- | --- | --- | --- |
| 00 | PRD 需求分析与理解 | `$cross-app-fullstack-dev` | 用户原始需求、wiki、蓝湖、截图、历史 issue、README | 需求背景、目标、场景、影响应用初判、事实/假设/待确认项 | `development/<version>/task_xx/00-requirements-analysis.md`（研发文档）或 `prd/<version>/task/task_xx/`（需求概要） |
| 01 | 需求拆解 | `$cross-app-fullstack-dev` | `00-requirements-analysis.md`、README、应用清单 | 需求项、非目标、应用范围、用户故事、验收口径、数据/权限/兼容性要求 | `development/<version>/task_xx/01-requirements-details.md` |
| 02 | 方案设计与任务拆解 | `$cross-app-fullstack-dev` + 领域 skill | `01-requirements-details.md`、仓库扫描结果 | 跨应用职责、技术栈画像、架构图、契约、数据、执行拓扑、任务拆解、人工人天估算 | `development/<version>/task_xx/02-solution-design.md` |
| 02 Task | 多任务拆分建议 | `$cross-app-fullstack-dev` | 01 需求拆解、02 方案、复杂度判断 | 拆分原因、子任务清单、任务边界、依赖拓扑、并行计划、版本合并计划、用户确认项 | `prd/<version>/02-task-splitting.md`（全局） |
| 03 | Contract Review | `$cross-app-fullstack-dev` + 对应应用 skill | 02 方案、交互契约 schema | 契约审查问题、契约修正建议、是否允许消费方接入 | `development/<version>/task_xx/03-contract-review.md` |
| 04 | 测试用例设计 | `$cross-app-fullstack-dev` + 测试 skill | 00/01/02/03 阶段文档、PRD 验收口径 | PRD 覆盖矩阵、测试用例、跨应用链路用例、数据/权限/异常用例 | `development/<version>/task_xx/04-test-cases.md` |
| 04 API | 分应用接口文档 | `$cross-app-fullstack-dev` + 对应应用 skill | 02 方案、03 Contract Review、04 测试用例 | 分应用接口路径/主题/SDK、请求参数、返回参数、错误码、权限、分页、幂等、mock 警示 | `development/<version>/task_xx/04-api-interface-docs.md` |
| 05 | 实施确认 / 编码准备 | `$cross-app-fullstack-dev` | 02 方案、03 Contract Review、04 测试用例、04 API 接口文档、仓库分支、SQL/制品依赖判断 | 编码确认包、SQL、制品依赖策略、联调计划、验证计划 | `development/<version>/task_xx/05-implementation-readiness.md`、`development/<version>/task_xx/05-db-changes.sql` |
| 06 | 契约生产方 / 后端开发 | 对应应用 skill 或 fallback | 05 确认包、SQL、Contract Review、04 测试用例、04 API 接口文档 | 代码、交互契约、样例/Mock/Stub、开发制品、接口一致性自查 | `development/<version>/task_xx/06-producer-code-change.md` |
| 07 | 消费方 / 前端开发 | 对应应用 skill 或 fallback | 05 确认包、上游契约、样例/Mock/Stub/制品、04 测试用例、04 API 接口文档 | 页面、接口接入、消息消费、批处理、SDK 调用、配置变更、接口一致性自查 | `development/<version>/task_xx/07-consumer-code-change.md` |
| 08 | 测试验证 | `$api-test-dev`、`$fe-tdd-workflow-init`、`$fe-tdd-workflow` 或 fallback | 04 测试用例、06/07 代码变更、测试基础设施 | 单元/组件/契约/API/消息/SDK/集成测试结果、逐条用例校验、阻塞项、回归建议 | `development/<version>/task_xx/08-test-validation.md`、必要时 `development/<version>/task_xx/09-e2e-validation.md` |
| 09 | E2E / 联调验证 | `$cross-app-fullstack-dev` + 对应应用 skill | `04-test-cases.md`、`08-test-validation.md`、可运行应用、契约与数据准备 | 最小联调拓扑、链路用例、逐条链路校验、问题处理 | `development/<version>/task_xx/09-e2e-validation.md` |
| 10 | 代码审查 | 对应应用 skill + `$cross-app-fullstack-dev` | 代码 diff、阶段文档、测试结果 | 分应用 review 发现、需求/用例覆盖缺口、严重级别、修复建议、测试缺口 | `development/<version>/task_xx/10-code-review.md` |
| 11 | 交付收尾 | `$cross-app-fullstack-dev` | 全部阶段产物、最终代码、测试与 review | 交付摘要、PRD 与用例闭环、复用经验、后续关注项、文档回填检查 | `development/<version>/task_xx/11-summary.md` |
| Task | 子任务独立流程 | `$cross-app-fullstack-dev` + 对应应用 skill | 全局 01/02/02 Task/03/04/04 API/05，子任务说明 | 子任务 00-11 全套阶段产物、任务级测试、任务级 E2E、任务总结 | `development/<version>/task_xx/` |
| Fix | 缺陷排查修复 | `$api-test-dev` + 后端/前端应用 skill | 测试失败、CR 问题、用户 bug | 复现、根因、修复方案、回归结果 | `development/<version>/fixes/<fix-slug>/` 或 `spec/fixes/<fix-slug>/` |

## 阶段细则

### 00 PRD 需求分析与理解

输入：
- 用户原始需求、wiki、蓝湖、截图、会议纪要、历史 issue。
- 当前工作区 `README.md` 中的版本目录、应用清单和文档约定。

输出：
- 原始输入归档。
- 需求来源、版本号、业务背景、影响应用初判。
- PRD 疑问、逻辑不理解、描述不清晰、验收口径缺失的问题清单。
- 针对每个问题给出建议理解、可选处理方案、影响范围和需要用户确认的点。
- 全部疑问的关闭状态；未关闭时不得进入 01 需求拆解。

落盘：
- 默认 `00-requirements-analysis.md`。
- 与后续阶段文档放在同一个需求目录下；原始素材可放同目录 `sources/`。

门禁：
- `00-requirements-analysis.md` 中“PRD 疑问与澄清闭环”必须全部为“已解答 / 已确认处理 / 不影响后续”，且阶段结论中的“是否进入需求拆解”为“是”。
- 如果仍有“待用户解答 / 阻塞”，只向用户汇报问题和建议，不进入 `01-requirements-details.md`。

### 01 需求拆解

输入：
- `00-requirements-analysis.md`。
- README 与 `app-inventory.md`。
- 仓库扫描结果初版。

输出：
- 需求项明细、非目标、约束、验收口径。
- 必改 / 可选 / 不变应用。
- 跨系统交互假设、待确认项。

落盘：
- 默认 `01-requirements-details.md`。

### 02 方案设计与任务拆解

输入：
- `01-requirements-details.md`。
- 受影响应用职责、仓库分支、现有接口和数据模型。

输出：
- 分应用职责拆分。
- 应用技术栈画像：语言、框架、包管理、构建命令、测试命令、运行方式、部署单元。
- 架构图决策：简单变更可说明无需架构图；复杂跨应用、多交互方式、新增组件、部署拓扑变化或高风险链路必须给出架构图。
- 技术选型与新增组件评估：复用/新增、替代方案、引入成本、运维影响、风险约束、确认项。
- 交互契约矩阵：REST/HTTP、GraphQL、RPC/gRPC、MQ/事件、WebSocket、文件交换、SDK、共享数据库、定时任务、Webhook、低代码配置。
- 端到端链路：入口、契约生产方、消费方、数据持久化、异步任务、外部系统。
- 契约 schema、数据 schema、权限/租户、错误处理、发布运维。
- 依赖图、分应用任务、串行/并行策略。
- 是否建议进入多任务模式；如果建议拆任务，引用 `02-task-splitting.md` 并等待用户确认。
- 任务优先级与人工开发人天估算。

落盘：
- 默认 `02-solution-design.md`。

### 02 Task 多任务拆分建议

输入：
- `01-requirements-details.md`。
- `02-solution-design.md` 初稿。
- 应用技术栈画像、交互契约矩阵、依赖图、测试矩阵和人工人天估算。

输出：
- 是否建议拆任务的判断依据。
- 子任务清单：`task_00`、`task_01`、`task_02` 等。
- 每个子任务的目标、范围、不做范围、覆盖需求 ID、责任应用、主要契约、依赖任务、可并行性、任务目录。
- 全局对齐矩阵：全局需求、契约、接口、测试用例如何映射到子任务。
- 版本合并计划：子任务完成后如何统一做集成测试、E2E、代码审查和收尾。
- 用户确认项。

落盘：
- 默认 `02-task-splitting.md`。
- 用户确认采用多任务模式后，创建 `task/README.md` 与 `task/task_xx/` 任务包。

门禁：
- 未经用户明确确认，不得进入多任务模式，不得创建子任务包或把子任务交给多人并行开发。
- 用户确认后，每个子任务必须独立跑 00-11 流程，并在完成后回填全局版本流程。
- 领取/认领已有 `task_xx` 是轻量动作：只创建 `development/<version>/task_xx/` 目录、更新“已领取”状态，最多补 `00-requirements-analysis.md`。不要为领取动作预生成 `01-11`、SQL、测试、接口或实施确认占位文件；到达对应阶段时再创建对应产物。

### 03 Contract Review

输入：
- 02 方案里的交互契约 schema。
- 管理端 / SaaS 侧 / 服务间 / 消息 / 文件 / SDK / 数据共享边界。

输出：
- 契约命名、请求响应、消息结构、文件格式、SDK API、错误处理、权限租户、兼容性问题。
- 是否允许消费方按当前契约、Mock、Stub 或开发制品接入。

落盘：
- 默认 `03-contract-review.md`。

### 04 测试用例设计

输入：
- `00-requirements-analysis.md`、`01-requirements-details.md`、`02-solution-design.md`、`03-contract-review.md`。
- PRD 验收口径、业务场景、跨应用链路、数据/权限/异常边界。

输出：
- PRD / 需求项到测试用例的覆盖矩阵。
- 功能、契约、跨应用链路、数据、权限、异常、兼容性和回归用例。
- 每条用例的前置条件、步骤、预期结果、覆盖应用、验证方式和优先级。
- 未覆盖项、不可测项、需人工确认项。

落盘：
- 默认 `04-test-cases.md`。
- 该文件是编码前门禁，后续测试验证、E2E 和代码审查必须逐条引用用例编号回填结果。

### 04 API 分应用接口文档

输入：
- `02-solution-design.md`、`03-contract-review.md`、`04-test-cases.md`。
- 已确认的 HTTP / GraphQL / RPC / MQ / 文件 / SDK / 低代码配置契约。

输出：
- 分应用接口总览：接口 ID、生产方、消费方、交互方式、路径/主题/文件/SDK、权限、幂等、状态。
- 每个接口的请求参数、返回参数、错误码、分页/排序/筛选、租户/权限、重试/幂等、示例。
- mock、stub、临时替代或未实现项的 `MOCK_ALERT` 清单。
- 与 Contract Review、测试用例和实施确认包的一致性检查。

落盘：
- 默认 `04-api-interface-docs.md`。
- 该文件是编码前门禁，后续生产方和消费方实现不得偏离；如需改接口，先回填并重新让用户确认。

### 05 实施确认 / 编码准备

输入：
- 02 方案、03 Contract Review、04 测试用例、04 API 分应用接口文档、仓库扫描结果。
- 数据库变更判断、服务间依赖判断。

输出：
- 目标应用与目标分支。
- 预计改动目录/文件范围。
- 跨应用交互契约 schema 与 mock/样例/Stub。
- SQL 文件路径、执行顺序、幂等性、环境、回填说明。
- 多应用或多数据库 SQL 聚合方式：按应用/数据库分段、明显分隔标记、每段执行顺序与目标库。
- 制品依赖策略：生产方模块、消费方模块、制品类型、开发版本、打包命令、引用方式、回退方式。
- 依赖拓扑：串行应用、可并行应用、阻塞点、联调汇合点。
- 验证命令、联调方式、编码前待确认项。
- `04-test-cases.md` 是否覆盖 PRD 和需求拆解的确认结论。
- `04-api-interface-docs.md` 是否覆盖全部接口并与 Contract Review、测试用例一致；存在接口缺口时先回到接口文档补齐。

落盘：
- 默认 `05-implementation-readiness.md`。
- 默认 `05-db-changes.sql`，无 SQL 变更也要有说明型占位文件。
- 如果一个需求影响多个数据库，仍可使用一个总 `05-db-changes.sql`，但必须按应用和数据库聚合分段；README 有更细目录规则时，可拆成多个 SQL 文件，并在实施确认包中给出总执行索引。

### 06 契约生产方 / 后端开发

输入：
- 05 实施确认包。
- SQL、Contract Review 结论、制品依赖策略。
- `04-test-cases.md` 中生产方、契约、数据和异常相关用例。
- `04-api-interface-docs.md` 中生产方负责的接口定义。

输出：
- 契约生产方代码变更。
- 交互契约、样例响应、事件样例、Mock、Stub 或可调用入口。
- 开发制品安装/发布和消费方引用记录。
- 阻断性自查结果。
- 接口实现与 `04-api-interface-docs.md` 的一致性自查；如存在 mock/stub/临时替代，输出 `MOCK_ALERT`。

落盘：
- 默认 `06-producer-code-change.md`。

### 07 消费方 / 前端开发

输入：
- 05 实施确认包。
- 上游已确认的契约、样例、Mock、Stub、开发制品或可调用入口。
- `04-test-cases.md` 中消费方、页面流程、权限和异常相关用例。
- `04-api-interface-docs.md` 中消费方需要调用/消费的接口定义。

输出：
- 页面、路由、权限、API 接入、消息消费、批处理、SDK 调用、配置、状态管理、组件变更。
- 消费方阻断性自查结果。
- 消费方调用与 `04-api-interface-docs.md` 的一致性自查；如使用 mock/stub/临时替代，输出 `MOCK_ALERT`。

落盘：
- 默认 `07-consumer-code-change.md`。

### 08 测试验证

输入：
- `04-test-cases.md`。
- 后端和前端代码变更。
- 阶段方案、接口契约、SQL、测试基础设施。

输出：
- 单元 / 组件 / 契约 / API / 消息 / SDK / 服务集成测试范围。
- T1/T2/T3 或低成本优先选择理由。
- 逐条校验 `04-test-cases.md` 中的用例编号，记录通过、失败、阻塞、跳过原因和证据。
- 执行命令、结果、失败和阻塞项。
- 需要时补最小联调拓扑 smoke 或跨应用 E2E 结果。

落盘：
- 默认 `08-test-validation.md`。
- 需要 E2E 时补 `09-e2e-validation.md`。
- 多任务模式下，子任务内仍按本阶段完成任务级测试；全部子任务完成后，全局版本目录额外产出 `08-version-integration-validation.md`。

### 09 E2E / 联调验证

输入：
- `04-test-cases.md`、`08-test-validation.md`。
- 可运行的目标应用、契约、测试数据和必要环境。

输出：
- 最小联调拓扑。
- 端到端链路用例。
- 对跨应用链路类测试用例逐条回填结果。
- 联调问题与处理结果。

落盘：
- 默认 `09-e2e-validation.md`。
- 多任务模式下，子任务内仍按本阶段完成任务级 E2E 或说明跳过原因；全部子任务完成后，全局版本目录额外产出 `09-version-e2e-validation.md`。

### 10 代码审查

输入：
- 代码 diff。
- 00-09 阶段文档。
- 测试结果。

输出：
- 按应用拆分的发现。
- 严重级别、影响、建议修复方式。
- PRD/测试用例覆盖缺口、测试缺口和残余风险。

落盘：
- 默认 `10-code-review.md`。

### 11 交付收尾

输入：
- 全部阶段文档。
- 最终代码、测试结果、review 结论。

输出：
- 交付摘要。
- PRD 需求项、测试用例、实现证据、验证证据闭环。
- 可复用契约、组件、SQL、制品、测试经验。
- 后续关注项、发布注意事项。
- 文档一致性检查结果。

落盘：
- 默认 `11-summary.md`，与前序阶段文档放在同一个需求目录下。
- 多任务模式下，全局 `11-summary.md` 必须汇总所有 `task_xx/11-summary.md`、未完成项、`MOCK_ALERT`、版本级集成测试和版本级 E2E 结论。

## 多任务模式执行路径

当用户确认进入多任务模式后：

1. 全局版本先完成 `00`、`01`、`02`、`02-task-splitting.md`，并按需要完成全局 `03`、`04`、`04-api-interface-docs.md`、`05`。
2. 创建 `task/README.md` 和 `task/task_xx/`。
3. 每个 `task_xx` 独立执行 00-11 阶段，可继承全局文档，但必须写清继承范围和本任务差异；若用户只是领取任务，先只创建研发目录与可选 00 阶段文档，不预铺后续占位文件。
4. 每个 `task_xx` 必须独立完成任务级测试验证；存在 E2E 链路时也要做任务级 E2E，不涉及时说明原因。
5. 全部子任务完成后，回到全局版本目录：
   - 汇总需求覆盖、契约、接口、SQL、制品、测试证据、`MOCK_ALERT`。
   - 产出 `08-version-integration-validation.md`。
   - 产出 `09-version-e2e-validation.md`。
   - 再执行全局 `10-code-review.md` 和 `11-summary.md`。

## 子 skill 交接包

交给任何子 skill 前，至少提供：

- 当前阶段和目标。
- 应用名、仓库目录、本地路径、当前分支、脏工作区状态。
- 本应用职责、必改范围、不变范围。
- 上游阶段产物路径。
- 应用技术栈画像和无匹配 skill 时的 fallback 策略。
- 依赖的契约、SQL、制品、Mock、Stub 或样例。
- 是否已通过 Contract Review。
- 是否已生成并确认 `04-test-cases.md`。
- 是否已获得用户编码确认。
- 验证目标和推荐命令。

## 固定路由补充

- 基于 Python + Scrapy 框架的分布式爬虫系统开发、爬虫平台改造、下载中间件、任务分发、数据管道、代理策略、监控告警与爬虫问题排查，优先交给 `$distributed-spider-dev`，仓库内路径：`distributed-spider-dev`。
- 新初始化 Vue 前端项目、团队前端基线、从模板创建前端工程，优先交给 `$team-frontend-template`，仓库内路径：`fe-temp-skills/team-frontend-template-cursor-skill/skills/team-frontend-template`。
- `$fe-tdd-workflow-init` 只用于现有前端项目补测试环境，不再作为新建 Vue 工程初始化入口。
