# 模块落点图

## 总览

`<cola-backend-app>` 是一个按模块和业务包组织的 COLA 变体项目。这个 skill 抽象的是它背后的通用结构，不要求模块名必须叫 `mall-*`。它的关键点不是“标准 demo 式 executor 分层”，而是：

- 入口层拆成 `adapter` 和可选的 `adapter-backend`
- 契约层拆成 `client` 和可选的 `client-openapi`
- 应用实现集中在 `app`
- 领域抽象在 `domain`
- 基础设施实现集中在 `infrastructure`
- `start` 负责组装启动

## 依赖方向

```mermaid
flowchart LR
    start["start"] --> adapter["adapter"]
    start --> backend["adapter-backend"]
    start --> domain["domain"]
    adapter --> app["app"]
    backend --> app
    app --> client["client"]
    app --> infra["infrastructure"]
    infra --> domain
    domain --> client
    client --> openapi["client-openapi"]
```

## 模块职责

| 模块 | 主要职责 | 常见路径 | 不要放什么 |
| --- | --- | --- | --- |
| `adapter` | 管理端/前端/回调/OpenAPI 入口 | `controller/*`, `openapi/*`, `callback/*`, `configuration/*` | 业务编排、DO、Mapper |
| `adapter-backend` | 集成中心后台接口、后台管理接口、后台定时任务 | `backend/controller/*`, `backend/timers/*` | 领域模型、持久化实现 |
| `client` | 内部服务契约、Cmd/Qry、DTO、通用 model、校验 | `api/*`, `request/*`, `dto/*`, `model/*`, `validator/*` | Controller、RepositoryImpl、第三方对外 DTO |
| `client-openapi` | 面向第三方客户的契约、请求/响应、SDK 结构 | `openapi/*`, `callback/*` | 内部 service 接口、controller |
| `app` | 应用服务实现、编排、事件、调度、OpenAPI translator | `biz/*/*ServiceImpl`, `openapi/*/*ServiceImpl`, `scheduler/*`, `bizevent/*` | MyBatis DO、Mapper、XML |
| `domain` | 领域模型、仓储/网关抽象、领域参数、策略、领域服务 | `biz/*/model`, `biz/*/repository`, `biz/*/gateway`, `biz/*/param`, `biz/*/strategy` | Controller、Mapper、数据库实现 |
| `infrastructure` | 数据库/Mongo/Redis/HTTP/Workflow 等基础设施实现 | `biz/*/repository`, `biz/*/mapper`, `biz/*/model`, `resources/mapper/*`, `workflow/*`, `util/http/*` | Controller、对外 API 契约 |
| `start` | Spring Boot 组装与启动 | `pom.xml`, `src/main/resources` | 业务逻辑 |

其中 `mall-*` 只是当前参考项目的命名。迁移到其他项目时，可按下面的通用映射理解：

| 当前参考命名 | 通用含义 |
| --- | --- |
| `mall-adapter` | `adapter` |
| `mall-adapter-backend` | `adapter-backend` |
| `mall-client` | `client` |
| `mall-client-openapi` | `client-openapi` |
| `mall-app` | `app` |
| `mall-domain` | `domain` |
| `mall-infrastructure` | `infrastructure` |

## 典型代码映射

### 管理端接口

- Controller: `adapter/src/main/java/.../controller/...`
- Service interface: `client/src/main/java/.../api/...`
- Cmd/Qry/DTO: `client/src/main/java/.../request/...`, `dto/...`
- App impl: `app/src/main/java/.../biz/.../*ServiceImpl.java`

样例链路：

- `mall-adapter/.../FeeSubjectController.java`
- `mall-client/.../api/fee/FeeSubjectService.java`
- `mall-app/.../biz/fee/FeeSubjectServiceImpl.java`
- `mall-domain/.../biz/fee/repository/FeeSubjectRepository.java`
- `mall-infrastructure/.../biz/fee/repository/FeeSubjectRepositoryImpl.java`

### 第三方 OpenAPI

- 对外 request/response: `client-openapi`
- 内部 openapi service interface: `client/openapi`
- translator 和内部调用: `app/openapi`
- controller: `adapter/openapi`

样例链路：

- `mall-client-openapi/.../openapi/fee/...`
- `mall-client/.../openapi/fee/FeeSubjectOpenApiService.java`
- `mall-app/.../openapi/fee/FeeSubjectOpenApiServiceImpl.java`
- `mall-adapter/.../openapi/FeeSubjectOpenApiController.java`

### 后台管理接口与任务

- 后台接口: `adapter-backend/backend/controller`
- 后台定时任务: `adapter-backend/backend/timers`

样例：

- `mall-adapter-backend/.../BackendTaskController.java`
- `mall-adapter-backend/.../TaskMallJobs.java`

## 领域与基础设施的边界

### `domain`

- 允许放领域模型、仓储接口、网关接口、策略、参数对象
- 常见结构：`model`, `repository`, `gateway`, `param`, `strategy`, `service`
- 这里的 Repository 是抽象，不是实现
- 每个 `biz/<domain>` 优先承载单一领域语义下的模型和能力；新增功能先确认是否真的属于该领域模型，再决定复用、拆分还是通过领域服务协作

### `infrastructure`

- RepositoryImpl 通常实现 domain 中的 Repository 接口
- MyBatis 典型组合：
  - `model/*DO.java`
  - `mapper/*Mapper.java`
  - `resources/mapper/**/*.xml`
  - `repository/*RepositoryImpl.java`
- Mongo、Redis、HTTP client、Camunda 适配也都在这里
- MySQL 优先使用 MyBatis-Plus 风格：
  - `ServiceImpl<Mapper, DO>`
  - `LambdaQueryWrapper`
  - `lambdaQuery()` / `lambdaUpdate()`
  - `saveBatch` / `updateBatchById` / `page`
- 简单单表 CRUD、分页、条件查询、批量更新优先用 MyBatis-Plus，不要先写 XML 或注解 SQL。
- 只有复杂联表、窗口函数、数据库方言特性、或链式表达明显失真时，再使用 XML mapper。

## 项目特有注意点

- 这是 COLA 变体，不是必须写 `CommandExecutor`/`QueryExecutor` 的标准示例工程。
- 当前项目里 controller 往往注入 `client` 中定义的接口，真正 Bean 由 `app` 的 `*ServiceImpl` 提供。
- `app` 编译期依赖了 `infrastructure`，但业务边界仍要按 `domain -> infrastructure implementation` 维护，不要因为“能 import”就把层级写穿。

## 严格生成规范补充

- 管理端/前端 REST Controller 默认放到 `adapter/src/main/java/.../controller/<domain>/...Controller.java`，不要放到 `adapter/web` 或根 controller 包。
- DTO / Request / Response / Cmd / Qry / DO 必须有字段级中文 JavaDoc。
- 对外契约对象必须补 `@Schema`；请求对象必须补 JSR 校验；Controller 必须补 `@Tag`、`@Operation`，路径参数和查询参数尽量补 `@Parameter`。
- 简单 POJO 必须优先使用 Lombok `@Data`；全新项目不要手写 getter/setter。
- MySQL 常规表访问必须落成 `DO + Mapper extends BaseMapper + RepositoryImpl extends ServiceImpl<Mapper, DO>`；不要用 `JdbcTemplate` 实现常规 CRUD、条件查询或分页。
- 全新项目不需要保留历史坏结构时，必须严格按本规范生成，不要为了少改动保留不规范目录、POJO、契约或 ORM 写法。
