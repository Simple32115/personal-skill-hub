# 实施流程与编码约束

## 默认实施顺序

1. 明确入口通道。
2. 收敛 contract。
3. 实现 app 编排。
4. 补 domain 抽象。
5. 补 infrastructure 实现。
6. 回到 adapter 暴露接口。
7. 进行验证与交付说明。

## 先做哪一层

### 新增管理端或前端接口

优先顺序：

1. `client` 定义 interface、Cmd/Qry、DTO
2. `app` 实现 `*ServiceImpl`
3. `domain` / `infrastructure` 补齐抽象和实现
4. `adapter` 新增或修改 controller

### 新增第三方 OpenAPI

优先顺序：

1. `client-openapi` 定义对外 request/response
2. `client/openapi` 定义内部 openapi service interface
3. `app/openapi` 做 translator 和编排
4. `adapter/openapi` 暴露 controller
5. 需要时再补 domain / infrastructure

### 新增后台接口或后台任务

优先顺序：

1. 判断是否属于“集成中心后台/后台任务”语义
2. 若是，则入口落在 `adapter-backend`
3. 复用或补 `client` 接口与 `app` 实现
4. 任务编排需要的数据访问，仍走 `domain` + `infrastructure`

## 编码约束

### Adapter 层

- 负责参数接收、认证、租户或操作者注入、调用 service、返回 response。
- 不要把核心业务判断堆在 controller 里。
- 管理端接口常见返回类型是 `SingleResponse`、`PageResponse`。
- 后台接口常见会带签名校验，如 `@CheckSignAuth`，优先沿用现有模式。

### Client 层

- `api/*` 放内部 service interface。
- `request/*` 放 Cmd/Qry/request POJO。
- `dto/*` 放返回 DTO 或共享 DTO。
- 若是第三方公开契约，优先去 `client-openapi`，而不是 `client/dto`。

### App 层

- `*ServiceImpl` 是主要编排实现。
- 可以做 DTO/param/domain 之间转换、流程编排、调用多个 repository/gateway。
- 不要把 MyBatis Wrapper、Mapper XML 细节泄漏到 controller。
- 若是对外 OpenAPI 的转换逻辑，优先放 `app/openapi/*ServiceImpl`。

### Domain 层

- 放领域实体、值对象、仓储抽象、网关抽象、领域策略。
- 领域对象命名优先按业务语义，如 `FeeSubject`，不要带 `DO`。
- Repository 接口按业务能力定义，不按数据库语句命名。
- 新增或改动能力时，先判断它属于哪个领域模型，再决定落到哪个 `biz/<domain>`。
- 模型能力规划和职责边界是重要约束，不要在一个领域模型里混入别的领域语义；跨域需求优先通过领域服务或多个模型协作完成。

### Infrastructure 层

- MyBatis 组合优先保持：
  - `*DO.java`
  - `*Mapper.java`
  - `mapper/**/*.xml`
  - `*RepositoryImpl.java`
- RepositoryImpl 常见模式是：
  - 实现 domain 中的 Repository 接口
  - 使用 `Converter` 做 domain 和 DO 转换
  - 使用 MyBatis-Plus `ServiceImpl<Mapper, DO>`
- 访问 MySQL 时默认优先写 MyBatis-Plus 风格代码：
  - `lambdaQuery().eq(...).one()`
  - `lambdaQuery().like(...).page(...)`
  - `saveBatch(...)`
  - `updateBatchById(...)`
  - `LambdaQueryWrapper` / `LambdaUpdateWrapper`
- 对简单查询、分页、存在性判断、批量保存更新，不要优先引入 XML mapper 或注解 SQL。
- XML mapper 仅在复杂 SQL 明显更清晰或 MyBatis-Plus 无法自然表达时使用。
- 注解 SQL 优先级低于 XML mapper，除非项目已有明确既定模式。
- 外部 HTTP、Redis、Mongo、Camunda 等适配也落这里。

## 设计输出约定

对复杂需求，先给一个“模块落点清单”，至少回答：

- 入口在哪个模块、哪个包
- 需要新增哪些 client/openapi 契约
- app 层由谁编排
- domain 需要新增什么抽象
- 这次能力归属哪个领域模型，是否越过了现有模型职责边界
- infrastructure 需要实现哪些 repository/gateway/mapper，以及是否真的需要 XML
- 是否涉及配置、库表、Mongo、缓存、定时任务、工作流
- 怎么验证

## 验证清单

- skill 文件结构可通过 `quick_validate.py`
- 若改动 Java 代码，至少说明影响模块
- 若改 controller/openapi，给出接口路径、主要入参、主要返回
- 若改 repository/mapper/xml，确认 domain 抽象和 infrastructure 实现是一一对应的
- 若改后台任务，说明触发方式、幂等性、日志和失败处理
- 若改第三方 OpenAPI，确认 `client-openapi` 契约与 `app/openapi` translator 一致

## 常见误区

- 在 `adapter` 里直接 new/调用 infrastructure 组件
- 把内部 DTO 放到 `client-openapi`
- 在 `app` 里直接返回 DO
- 在 `domain` 里写 MyBatis、Mongo、HTTP 细节
- 新增功能时只改 controller 和 app，不补 client 契约
- 明明属于另一个领域模型的能力，却为了省事塞进当前 `biz/<domain>` 的 model/service/repository
- 明明是 MyBatis-Plus 可以覆盖的单表查询，却先写 XML 或 `@Select`
