# 阶段产物落盘约定

## 总原则

- 先读取当前工作区根目录 `README.md`，按 README 的目录规则落盘。
- 只有 README 没写清目录规范时，才用默认 `spec/` 约定兜底。
- 当前工作区如果本身就是文档协调仓，允许使用 `prd/`、`docs/`、`tests/`、`development/`、`fixes/` 这样的目录，不强行改成 `spec/`。
- 每个阶段文档落盘后，都要先向用户汇报产物路径并等待确认；用户回复 `1` 后再进入下一阶段。
- 公共文档默认不落某一台电脑的本地绝对路径；优先写仓库名、相对目录、版本号与逻辑应用名，本机路径映射由 `local-env.yaml` 一类本地配置承载。
- 当 PRD、蓝湖标题、需求单中已经有稳定版本号时，优先直接使用该版本号作为目录名；只有没有稳定版本标识时，才退回日期或短名。
- 设计源材料（蓝湖导出 markdown、截图、原始需求说明）优先归档到当前需求目录下的 `sources/`，不要和阶段文档分散到不同目录。
- 编码前默认要有 SQL 产物。涉及数据库变更时产出真实 SQL；无数据库变更时，也要产出带说明注释的 SQL 占位文件。
- SQL 变更可能涉及多个应用或不同数据库时，必须按应用和数据库聚合分段，使用明显的分隔注释，并在实施确认文档中给出执行索引。
- 大版本采用多任务模式时，版本全局文档仍保留在同一版本目录下，子任务统一放入 `task/task_xx/`；用户确认前不得创建子任务包。
- 领取/认领已有子任务时，研发过程目录按 README 规则创建到 `development/<version>/task_xx/`，只标记已领取并最多产出 `00-requirements-analysis.md`。不要提前生成后续阶段或 SQL 占位文件；占位 SQL 只在进入 05 实施确认/编码准备阶段时按需产出。

## README 优先级

### 优先级 1：当前工作区 README

如果 README 明确了文档目录，例如：

- `prd/<版本号>/`
- `docs/front/<版本号>/`
- `docs/backend/<版本号>/`
- `tests/<版本号>/`
- `development/<版本号>/`
- `fixes/<版本号或问题单号>/`

则按 README 执行，并把阶段文档映射到对应目录。

### 优先级 2：默认 `spec/`

当前两者都没有时，使用：

```text
spec/
  features/
    <feature-slug>/
  fixes/
    <fix-slug>/
```

## 默认 `spec/` 结构

### 新功能

```text
spec/
  features/
    <feature-slug>/
      sources/
      00-requirements-analysis.md
      01-requirements-details.md
      02-solution-design.md
      02-task-splitting.md
      03-contract-review.md
      04-api-interface-docs.md
      04-test-cases.md
      05-implementation-readiness.md
      05-db-changes.sql
      06-producer-code-change.md
      07-consumer-code-change.md
      08-test-validation.md
      08-version-integration-validation.md
      09-e2e-validation.md
      09-version-e2e-validation.md
      10-code-review.md
      11-summary.md
      task/
        README.md
        task_00/
          README.md
          task-brief.md
          00-requirements-analysis.md
          ...
```

### 缺陷修复

```text
spec/
  fixes/
    <fix-slug>/
      bug-report.md
      fix-plan.md
      fix-changelog.md
      review.md
```

## PRD 需求任务目录 与 研发过程目录 分离约定

**重要原则**：
- `prd/` 目录：仅放 **PRD 需求任务拆解**（需求分析、任务拆分、版本级全局文档），不包含研发过程文档
- `development/` 目录：放 **研发过程文档**（方案设计、契约、接口、SQL、实施确认、代码变更、测试验证、审查、收尾）

**目录分离规则**：

| 目录 | 放什么 | 不放什么 |
| --- | --- | --- |
| `prd/<version>/task/` | 任务级需求分析、任务概要（task-brief）、版本级全局文档 | 研发过程文档 |
| `development/<version>/task_xx/` | 该任务的完整 00-11 阶段研发文档 | PRD 需求拆解 |

**多任务模式下目录结构**：

```text
prd/
  p0/
    v0.1.0/
      00-requirements-analysis.md      # 版本级需求分析
      01-requirements-details.md      # 版本级需求拆解
      02-solution-design.md           # 版本级方案设计
      02-task-splitting.md            # 版本级任务拆分
      03-contract-review.md           # 版本级契约审查
      04-test-cases.md                # 版本级测试用例
      04-api-interface-docs.md         # 版本级接口文档
      task/
        README.md                      # 任务包索引
        task_00/
          README.md                    # 任务概要
          task-brief.md                # 任务brief
        task_01/
          README.md
          task-brief.md
        ...

development/
  p0/
    v0.1.0/
      task_00/
        00-requirements-analysis.md    # 继承版本级，可补充本任务差异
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

**判断标准**：
- 如果当前仓库是**文档协调仓**（如 `ai-data-coordinate`），且 README 已明确 `prd/` 和 `development/` 分离，则按此约定执行。
- 如果 README 只有单一目录规范（如 `spec/`），则全部文档放在同一需求目录下。
- 如果文档协调仓的 README 没有明确约定，则默认 `prd/` 仅放需求拆解和任务概要，`development/` 放研发过程。

## 与 AI Native 流程的映射


| 流程阶段               | 默认文件                                                   | README 为文档仓时的推荐目录                                              |
| ------------------ | ------------------------------------------------------ | -------------------------------------------------------------- |
| 00 PRD 需求分析与理解    | `00-requirements-analysis.md`                          | `development/<版本号>/` 或 README 指定同一需求目录                         |
| 01 需求拆解            | `01-requirements-details.md`                           | `development/<版本号>/` 或 README 指定同一需求目录                         |
| 02 方案设计与任务拆解     | `02-solution-design.md`                                | `docs/front/<版本号>/`、`docs/backend/<版本号>/`、`development/<版本号>/` |
| 02 Task 多任务拆分建议  | `02-task-splitting.md`                                 | `development/<版本号>/` 或 README 指定同一需求目录                         |
| 03 Contract Review | `03-contract-review.md`                                | `docs/backend/<版本号>/` 或 `development/<版本号>/`                   |
| 04 测试用例设计          | `04-test-cases.md`                                    | `tests/<版本号>/` 或 README 指定同一需求目录                              |
| 05 实施确认 / 编码准备     | `05-implementation-readiness.md` + `05-db-changes.sql` | `development/<版本号>/` + `docs/backend/<版本号>/`                   |
| 06 契约生产方 / 后端开发    | `06-producer-code-change.md`                           | `development/<版本号>/`                                           |
| 07 消费方 / 前端开发      | `07-consumer-code-change.md`                           | `development/<版本号>/`                                           |
| 08 单元测试 / 集成测试    | `08-test-validation.md`                                | `tests/<版本号>/`                                                 |
| 08 Version 版本集成测试   | `08-version-integration-validation.md`                 | `tests/<版本号>/` 或 README 指定同一需求目录                         |
| 09 E2E / 联调验证       | `09-e2e-validation.md`                                 | `tests/<版本号>/`                                                 |
| 09 Version 版本 E2E     | `09-version-e2e-validation.md`                         | `tests/<版本号>/` 或 README 指定同一需求目录                         |
| 10 代码审查             | `10-code-review.md`                                    | `development/<版本号>/` 或 `tests/<版本号>/`                          |
| 11 交付收尾             | `11-summary.md`                                        | README 指定同一需求目录                                                  |
| Task 子任务             | `task/README.md`、`task/task_xx/`                      | README 指定同一版本目录下的 `task/`                                      |


每一行映射完成并落盘后，都要执行同一个门禁动作：汇报阶段结论与文件路径，提示“回复 `1` 继续下一阶段”。

## 命名规则

- `feature-slug` 使用 kebab-case，例如 `merchant-settle-opening`
- `fix-slug` 使用 `fix-` 前缀，例如 `fix-tenant-switch-error`
- 版本目录优先使用 README 已经建议的稳定标识，例如 `v1.4.3`、`REQ-2026-001`
- 当需求来源页明确展示 `V1.4.1运维专项` 这类版本名时，优先原样使用，而不是自行缩写或替换成时间戳目录。

## 最低内容要求

### PRD 需求分析与理解文档

- 背景与目标
- 用户角色
- 核心场景
- 影响应用初判
- PRD 疑问与澄清闭环：疑问、逻辑不理解、描述不清晰、验收口径缺失、建议理解、用户答复、关闭状态
- 进入需求拆解门禁：全部疑问必须关闭，未关闭时不能进入 `01-requirements-details.md`
- 原始输入来源与版本标识

### 需求拆解文档

- 需求项明细
- 非目标
- 约束
- 验收口径
- 已确认假设

### 方案设计与任务拆解文档

- 分应用职责拆分
- 应用技术栈画像
- 架构图决策与架构图
- 技术选型与新增组件评估
- 交互契约矩阵
- 数据 schema
- 分应用任务拆解
- 任务优先级与人工开发人天估算
- 是否建议多任务模式；建议时必须引用 `02-task-splitting.md`
- 风险与待确认项

### 多任务拆分建议文档

- 是否建议拆任务的判断依据
- 子任务清单、任务边界、覆盖需求 ID、责任应用、主要契约、依赖关系和可并行性
- 全局对齐矩阵：需求、契约、接口、测试、SQL、制品如何映射到子任务
- 版本合并计划：需求覆盖合并、契约合并、SQL 合并、制品合并、版本集成测试、版本 E2E、统一审查和收尾
- 用户确认项：未确认前不得进入多任务模式

### 实施确认文档

- 目标应用与分支
- 预计改动范围
- 跨应用契约 schema
- 数据与配置变更
- SQL 文件路径、执行顺序、适用环境、回填说明
- 验证计划
- 编码前待确认项

### Contract Review 文档

- 审查契约范围
- 审查结论与问题分级
- 契约修改建议
- 是否允许消费方接入

### 测试用例文档

- PRD / 需求项覆盖矩阵
- 测试用例明细：用例编号、覆盖需求、覆盖应用、交互方式、前置条件、步骤、预期结果、验证方式、优先级
- 跨应用链路用例
- 数据、权限、租户、异常、兼容性和回归用例
- 不可测、暂缓或需人工确认项

### 服务间依赖打包记录

- 生产方应用与模块
- 消费方应用与模块
- 依赖类型：Maven Jar / OpenAPI SDK / npm package / 仅接口契约
- 开发版本号，例如 `x.y.z-SNAPSHOT`、`x.y.z-alpha.0` 或 dev tag
- 生产方打包命令与消费方验证命令
- 回退或切换正式版本方式

### SQL 文件

- 文件名默认可用 `05-db-changes.sql`，或在 README 已定义后端目录时使用 `<feature-key>_db_changes.sql`
- 涉及 DDL、索引、初始化数据、回填、配置项时，统一落在 SQL 文件中
- 涉及多个应用或多个数据库时，SQL 可以落在一个总文件中，但必须用 `BEGIN APP: <应用>` / `END APP: <应用>` 与 `DATABASE: <database/schema>` 分隔；如果拆成多个 SQL 文件，必须额外提供总索引说明执行顺序
- 每个 SQL 分段都要写清目标应用、目标数据库、执行顺序、是否幂等、DDL/DML/回填/配置类型和责任后端应用
- 如果无数据库变更，SQL 文件中至少保留说明注释，例如 `-- no sql changes required for this change`

### 开发记录

- 已完成任务
- 变更文件
- 影响范围
- 服务间依赖包引用情况
- 测试建议

### 测试与审查文档

- 测试范围 / 审查范围
- 用例或发现列表
- 测试阶段必须逐条引用 `04-test-cases.md` 的用例编号，并回填执行结果、证据、失败/阻塞/跳过原因
- 多任务模式下，子任务要有任务级测试验证；全部子任务完成后，全局还要产出 `08-version-integration-validation.md` 和 `09-version-e2e-validation.md`
- 结果
- 缺口与阻塞项

## 推荐质量门禁

- 跨应用契约有新增或变化时，先落 `03-contract-review.md`
- 大版本或复杂需求在 02 阶段先评估是否拆任务；建议拆分时必须等待用户确认
- 编码前先落 `04-test-cases.md`，并确认 PRD/需求拆解覆盖完整
- 代码开发结束后先做阻断性自查，再进入测试
- 测试失败或 CR 阻塞项触发时，按 `fixes/` 流程记录根因与修复
