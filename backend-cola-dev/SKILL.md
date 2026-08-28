---
name: backend-cola-dev
author: Garret Huang
version: 1.0.0
description: 为基于阿里 COLA 的 Java 多模块后端项目提供需求分析、模块落点、接口契约、实现与验证指导。用于像 <cola-backend-app> 这类 `adapter / adapter-backend / client / client-openapi / app / domain / infrastructure / start` 结构的仓库。当需要新增或修改管理端 API、第三方 OpenAPI、后台管理接口、定时任务、应用服务、领域模型、Repository 接口、MyBatis 或 Mongo 持久化实现、缓存/工作流/第三方调用适配，或需要判断代码应该落在哪个模块和包下时使用。
---

# Backend COLA Dev

## Additional Conventions

- POJO 类字段必须补中文 JavaDoc 注释，至少说明字段业务含义；DTO、Request、Response、Cmd、Qry、DO、事件对象、配置对象都适用。
- DTO、DO、事件对象、配置对象等简单数据承载类必须优先使用 Lombok `@Data`；全新项目默认必须使用 Lombok，不要手写 getter/setter。
- 每层 POJO 之间的转换必须统一采用 `io.github.linpeilie:mapstruct-plus-spring-boot-starter`，通过 MapStruct Plus 的 `Converter`/`ConverterAdapter`（按项目既有封装命名）集中处理 DTO、Cmd/Qry、Domain Model、DO、Response 等对象转换；不要在 controller/app/domain/infrastructure 中散落 `BeanUtils.copyProperties`、手写逐字段搬运或 JSON 二次序列化转换。
- 对外接口契约必须显式表达请求结构、响应结构、参数必填/可选、长度/范围/格式、默认值、错误约束和接口语义。
- 对外接口契约对象必须补 Swagger/OpenAPI 注解（例如 `@Schema`）；Controller 必须补 `@Tag`、`@Operation`，路径参数和查询参数尽量补 `@Parameter`。
- 请求对象必须补 JSR 校验注解（例如 `@NotBlank`、`@NotNull`、`@Size`、`@Min`、`@Max`、`@Pattern`），不要只在文档里描述约束。
- 对外暴露的 service interface 方法默认补中文注释，说明方法作用、关键参数和返回值
- Controller 方法中的请求对象优先使用 COLA `Command` / `Query` 体系，响应优先使用 `SingleResponse`、`MultiResponse`、`PageResponse`、`Response`
- DTO、Response、Qry、Cmd 等对外契约对象尽量不要直接使用 `record`
- 当响应结构较复杂或存在复用价值时，优先拆成独立类，而不是把所有结构都内嵌在单个返回对象中
- Controller 路径默认使用 `adapter/.../controller/<domain>`；不要把管理端/前端接口平铺到 `adapter/web` 或根 controller 包。
- 全新项目不需要兼容历史坏结构时，必须严格按本 skill 约定重构/生成，不要为了少改动保留不规范目录、POJO、契约或 ORM 写法。

## Overview

先判断能力从哪个入口暴露，再按 `客户端契约 -> 应用编排 -> 领域抽象 -> 基础设施实现 -> 适配器暴露 -> 验证` 推进。这个 skill 面向通用 COLA 多模块项目，重点不是解释 COLA 概念，而是把需求落到正确模块、正确包路径和正确职责边界上。`<cola-backend-app>` 只是主要参考样例，不要求你的项目模块名必须带 `mall-` 前缀。

## Read References

| File | 作用 | 何时读取 |
| --- | --- | --- |
| [references/module-map.md](references/module-map.md) | 模块职责、依赖方向、代码落点速查 | 始终读取 |
| [references/workflow-playbook.md](references/workflow-playbook.md) | 实施顺序、编码约束、验证清单 | 始终读取 |
| [references/feature-recipes.md](references/feature-recipes.md) | 管理端 API、OpenAPI、后台任务、持久化变更的典型配方 | 新功能开发、复杂改造、落点不确定时读取 |

## Core Rules

- 优先沿用现有业务包和模块边界，不要把多模块工程写回单模块的 `controller/service/model` 平铺结构。
- 先判断入口来自 `adapter`、`adapter-backend`、`client-openapi`，还是内部应用层，再决定契约、controller 和实现落点；若当前项目模块名是 `mall-*`，把它们视为这一通用结构的一个实例。
- `client` 放内部接口、Cmd/Qry、DTO、枚举和校验；`client-openapi` 放第三方客户契约，不要混放。
- `domain` 放领域模型、Repository/Gateway 抽象、领域参数、领域服务/策略；`infrastructure` 放 DO、Mapper、XML、RepositoryImpl、Mongo/Redis/HTTP/Workflow 等实现。
- 分层对象转换必须以 MapStruct Plus 为统一基础能力：`adapter` 做入参/出参转换，`app` 做 Cmd/Qry、DTO 与领域模型转换，`infrastructure` 做 DO 与领域模型转换；转换逻辑集中在 converter/assembler/translator 等明确包下，不把转换细节写进业务编排。
- 所有新增或改动都优先围绕明确的领域模型提供能力，先判断它属于哪个 `biz/<domain>`；领域模型的能力规划和职责边界是硬约束，不要在一个模型里随意混入不属于该领域语义的功能。
- 即使当前项目里 `app` 编译期能看到 `infrastructure`，业务编排仍优先依赖 `domain` 抽象，不直接把 Mapper、DO、XML 当成应用层接口。
- 若一个需求跨多个领域，优先让多个领域模型或领域服务协作完成，不要为了图省事把跨域职责全部塞进单一模型或单一 Repository。
- 涉及 MySQL 访问时，默认采用 MyBatis-Plus 风格实现：`DO + Mapper extends BaseMapper + RepositoryImpl extends ServiceImpl<Mapper, DO>`、`LambdaQueryWrapper`、`lambdaQuery()`、`lambdaUpdate()`、批量能力与链式条件构造；能不用注解 SQL 或 XML mapper 就不要用。
- 只有在复杂联表、聚合统计、数据库特性强依赖、或 MyBatis-Plus 明显无法清晰表达时，才退回到 XML mapper；注解 SQL 优先级最低。
- App 层不得直接使用 `JdbcTemplate`、Mapper、DO 或 XML；常规 MySQL 访问必须经 `domain` Repository 抽象和 `infrastructure` MyBatis-Plus 实现。
- 全新项目默认不得使用 `JdbcTemplate` 实现常规 CRUD / 条件查询 / 分页；只有极少数 MyBatis-Plus 无法覆盖的数据库特性场景才可说明原因后使用。
- 对中大型需求，先给出“落点清单”：入口模块、client 契约、app 实现、domain 抽象、infrastructure 实现、配置/数据变更、验证方案。
- 对中大型需求，在真正编码前先给“后端实施确认包”：接口 schema、改动模块、预计文件范围、数据结构变化、SQL 文件、验证方式；等用户确认后再落代码。
- 编码前默认产出 SQL 文件。涉及 DDL、索引、初始化数据、回填、配置 SQL 时产出真实 SQL；无 SQL 变更时，也要产出带说明注释的 SQL 占位文件。
- 新表设计默认遵循以下约束：
  - 非计算用途的数值字段优先使用无符号类型
  - JSON 数据使用 `json` 字段类型，不用 `text` 兜底
  - 能用 `varchar` 就不要默认上 `text`
  - 状态/模式/步骤等小枚举优先评估 `tinyint unsigned`
  - 表结构尽量补 `version int unsigned`，每次数据变更递增
  - 若有登录用户参与创建或更新，评估增加 `create_by`、`update_by` JSON 字段，并通过统一用户实体承载转换
  - 代码注释、表注释、SQL 注释优先使用中文
- 类和方法尽量补中文注释，至少说明方法用途以及关键参数作用
- DTO / DO 字段注释、Swagger 注解和 JSR 校验是编码交付门禁；缺失时不得声称阶段完成。
- 新增跨层 POJO 转换时必须补对应 MapStruct Plus converter，并在测试中覆盖关键字段映射；已有项目若尚未引入该依赖，先在根 POM 的 `dependencyManagement` 或团队 BOM 中集中管理版本，再由需要转换能力的模块引用。
- mock 数据要集中管理，方便后续整体替换为真实实现，不要散落在 service/controller 中
- 尽量避免魔法数和魔法字符串，优先抽常量或枚举统一管理

## Workflow

1. 识别变更类型。
- 管理端或前端接口，通常从 `adapter` 开始。
- 第三方客户 OpenAPI，通常涉及 `client-openapi`、`client/openapi`、`app/openapi`、`adapter/openapi`。
- 集成中心后台接口或后台任务，通常落在 `adapter-backend`。
- 纯业务编排或内部能力增强，通常从 `app` 开始。
- 领域模型、仓储抽象、领域规则，通常落在 `domain`。
- 数据库、Mongo、缓存、三方调用、工作流实现，通常落在 `infrastructure`。

2. 先收敛契约。
- 内部服务能力优先查看 `client/api`、`client/request`、`client/dto`、`client/model`。
- 对外开放能力优先查看 `client-openapi` 和 `client/openapi`。
- 契约对象必须先定义字段 JavaDoc、`@Schema`、JSR 校验、默认值和可选性，再进入 app / infrastructure 实现。
- Controller 必须补 `@Tag`、`@Operation`，查询参数和路径参数补 `@Parameter`；请求体参数使用 `@Valid @RequestBody`，查询对象使用 `@Valid @ModelAttribute` 或等价校验方式。

3. 编码前先做实施确认。
- 对复杂需求，先列接口路径、请求参数、响应 DTO、关键字段说明、异常约定。
- 同时列模块落点、预计修改文件或目录、数据/配置变化、SQL 文件、验证方案。
- SQL 文件中至少写清：执行顺序、适用环境、是否幂等、是否包含初始化或回填、是否需要回滚说明。
- 在用户明确确认前，不直接进入代码落地。

4. 实现应用层编排。
- 在 `app` 的对应业务包下实现 `*ServiceImpl`、translator、listener、scheduler、event handler。
- 应用层负责业务编排，不负责 HTTP 暴露，不直接暴露数据库实现细节。

5. 补齐领域与基础设施。
- 新的实体、状态、仓储接口、网关接口、领域策略进 `domain`。
- 先确认能力属于哪个领域模型，再决定放入哪个 `biz/<domain>`；若和现有模型职责不一致，优先拆成新的领域对象、领域服务或协作关系，不要直接塞进当前模型。
- RepositoryImpl、DO、Mapper、XML、Mongo Repository、Gateway 实现、HTTP/Redis/Camunda 适配进 `infrastructure`。
- MySQL 常规表访问必须落成 `infrastructure/<domain>/model/*DO.java`、`mapper/*Mapper.java`、`repository/*RepositoryImpl.java`；`*DO` 使用 Lombok `@Data`、`@TableName`，主键使用 `@TableId`，字段补中文 JavaDoc。
- `RepositoryImpl` 默认继承 MyBatis-Plus `ServiceImpl<Mapper, DO>` 并实现 `domain` Repository；简单查询使用 `lambdaQuery()` / `lambdaUpdate()`，不要先写 XML 或注解 SQL。

6. 回到 adapter 暴露能力。
- Controller、callback、签名校验入口、后台管理入口放 adapter 模块。
- 管理端/前端 REST Controller 默认放 `adapter/.../controller/<domain>` 包。
- adapter 只做参数接收、tenant/operator 注入、调用 service、组装 response。

7. 验证。
- 先校验 skill 结构，再按实际改动决定是否编译、跑测试、做接口冒烟验证。

## Output Expectations

- 简单变更：直接给出模块落点并实现。
- 复杂变更：先写“后端实施确认包”，至少包含模块落点、接口 schema、数据变化、SQL 文件、验证方式；确认后再编码。
- 设计文档默认用中文，至少写清入口模块、client/openapi 契约、app 编排、domain 抽象、infrastructure 实现、数据与验证影响。

## Do Not

- 不要把内部 Cmd/Qry/DTO 放进 `client-openapi`。
- 不要把 MyBatis DO、Mapper、XML 暴露给 controller 或 app service 作为业务契约。
- 不要把 Repository 接口定义在 `infrastructure`。
- 不要在 DTO、Request、Response、Cmd、Qry、DO 中省略字段中文注释。
- 不要为简单 POJO 手写 getter/setter；全新项目默认使用 Lombok `@Data`。
- 不要发布缺少 Swagger/OpenAPI 注解和 JSR 校验的对外接口契约。
- 不要把管理端/前端 REST Controller 放在 `adapter/web` 这类非规范目录。
- 不要在常规 MySQL CRUD / 条件查询 / 分页场景使用 `JdbcTemplate` 替代 MyBatis-Plus。
- 不要在 MySQL 持久化里默认写 `@Select/@Update/@Insert` 这类注解 SQL。
- 不要在简单单表或常规条件查询场景下优先落 XML mapper。
- 不要新增与现有 `biz/<domain>` 并行、但语义重复的新顶级业务包。
- 不要在同一个领域模型里顺手堆入不属于该模型职责边界的能力。
- 不要在用户还没确认接口 schema 和改动范围前，直接一口气生成多模块代码。
- 不要在 SQL 文件还没产出并确认前，直接开始后端编码。

## Unified Foundation Constraint

- 所有代码生成过程中，尽量全应用保持基础能力统一，尤其是 JSON 处理、日期时间类型、公共工具类、对象转换、字符串工具、集合工具、序列化方式等，不要在同一应用里混用多套方案。
- 对象转换的统一基础能力固定为 `io.github.linpeilie:mapstruct-plus-spring-boot-starter`；除非项目已有更高优先级的正式替代方案并经用户确认，否则不得新增或继续扩散其他 Bean copy/mapper 框架。
- 如果项目中已经存在统一的 `ObjectMapper`、统一日期时间体系、统一工具类或公共封装，新增代码默认必须复用该方案。
- 只有在现有方案明显无法满足需求时，才允许引入新的同类能力，并需要先说明原因、替代关系和影响范围。
<!-- 2026-05-08 project rule addendum:
- 内部后端应用之间进行 Java 调用时，必须优先使用提供方应用发布的 `client` 制品和 Feign 契约；消费方不得在自身代码库中手抄或重新定义提供方的请求/响应 DTO、枚举或结构。
- Spring Bean 引用应使用 Lombok `@RequiredArgsConstructor` 配合 `final` 字段；不要只为了 Bean 注入手写构造方法。`@Value` 等配置值在构造参数绑定脆弱时，可以继续作为配置字段。
- 暴露 Feign 契约的提供方 `client` 制品应包含 Spring Boot 自动配置（`META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports`）和 `@EnableFeignClients(clients=...)`，使消费方只需增加依赖并注入接口，不需要在每个应用中重复扫描基础包或手动注册 Feign。
- Maven 依赖版本必须集中在根 POM 的 `dependencyManagement` 中管理；子模块不得重复声明已托管依赖的版本。
- 跨应用或外部 jar 依赖必须使用独立版本属性，即使当前值等于 `${project.version}`。不得使用消费方应用自身的 `${project.version}` 表示外部提供方制品版本。
- 项目文档、阶段记录、README 更新、设计说明和交付总结默认使用中文；仅代码标识符、类名、命令、路径、依赖坐标和不可避免的协议术语保留英文。
- 提供方 `client` 制品应包含可复用的 Feign 接口，以及消费方需要的请求对象、DTO 和枚举；消费方应引用该制品，并在自身 `domain` 网关 / `infrastructure` 适配器之后封装调用。
- mock 或种子数据不得硬编码在 service/controller/gateway Java 方法中。mock 数据应放入独立 JSON/resource 文件、数据库种子表或其他可替换的外部来源，并通过 `*.mode=mock|formal` 这类显式配置区分 mock 和正式实现。
- 每层 POJO 转换统一使用 `io.github.linpeilie:mapstruct-plus-spring-boot-starter`，依赖版本集中管理，转换类集中放置并测试关键字段映射。
- 任何可能进入用户可见链路的 mock/stub 路径，都必须返回或暴露明确的 `MOCK_ALERT` / `sampleData=true` 标记；在切换到正式数据或用户明确接受前，必须阻塞生产上线。
-->

## Project Rule Addendum 2026-05-08

- 内部后端应用之间进行 Java 调用时，必须优先使用提供方应用发布的 `client` 制品和 Feign 契约；消费方不得在自身代码库中手抄或重新定义提供方的请求/响应 DTO、枚举或结构。
- 提供方 `client` 制品应包含可复用的 Feign 接口，以及消费方需要的请求对象、DTO 和枚举；消费方应引用该制品，并在自身 `domain` 网关 / `infrastructure` 适配器之后封装调用。
- mock 或种子数据不得硬编码在 service/controller/gateway Java 方法中。mock 数据应放入独立 JSON/resource 文件、数据库种子表或其他可替换的外部来源，并通过 `*.mode=mock|formal` 这类显式配置区分 mock 和正式实现。
- 每层 POJO 转换统一使用 `io.github.linpeilie:mapstruct-plus-spring-boot-starter`，依赖版本集中管理，转换类集中放置并测试关键字段映射。
- 任何可能进入用户可见链路的 mock/stub 路径，都必须返回或暴露明确的 `MOCK_ALERT` / `sampleData=true` 标记；在切换到正式数据或用户明确接受前，必须阻塞生产上线。
