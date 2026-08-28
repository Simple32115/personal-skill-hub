# 典型功能配方

## 1. 新增管理端 CRUD 或查询接口

适用场景：

- 商场结算管理端、前端应用接口、内部页面接口

推荐落点：

1. `client/api/<domain>` 新增或修改 service interface
2. `client/request/<domain>` 新增 Cmd/Qry
3. `client/dto/<domain>` 新增 DTO/VO
4. `app/biz/<domain>` 新增或修改 `*ServiceImpl`
5. `domain/biz/<domain>` 补模型和 Repository 抽象
6. `infrastructure/biz/<domain>` 补 RepositoryImpl、DO、Mapper，必要时再补 XML
7. `adapter/controller/<domain>` 新增 controller 接口

交付时至少说明：

- API 路径
- Cmd/Qry/DTO 名称
- app 编排类
- 能力归属哪个领域模型，是否复用现有 `biz/<domain>`
- domain repository 能力
- infrastructure 读写实现

## 2. 新增第三方 OpenAPI

适用场景：

- 面向第三方客户、外部应用、签名校验接口

推荐落点：

1. `client-openapi` 定义对外 request/response/DTO
2. `client/openapi/<domain>` 定义内部 OpenAPI service interface
3. `app/openapi/<domain>` 实现 translator 和内部编排
4. `adapter/openapi` 暴露 controller
5. 需要的业务能力仍继续落到 `app/biz`、`domain`、`infrastructure`

重点检查：

- 对外契约和内部契约不要混
- translator 明确做“外部 DTO -> 内部 Cmd/Qry”的转换
- 错误码和返回结构在 openapi 语义下保持一致

## 3. 新增后台管理接口或定时任务

适用场景：

- 集成中心后台
- 后台任务管理
- 后台调度、巡检、补偿任务

推荐落点：

1. HTTP 入口放 `adapter-backend/backend/controller`
2. 定时任务放 `adapter-backend/backend/timers`
3. 复用 `client/api` 作为内部调用接口
4. 业务编排仍在 `app`
5. 数据访问仍走 `domain` + `infrastructure`

重点检查：

- 是否需要签名认证
- 是否需要日志、幂等、失败重试
- 是否需要和已有 `scheduler` / `timers` 语义对齐

## 4. 新增领域对象或数据持久化能力

适用场景：

- 新表、新字段、新 Mongo 集合
- 新的 repository 查询能力
- 新的第三方 gateway

推荐落点：

1. `domain/biz/<domain>/model` 新增领域模型
2. `domain/biz/<domain>/repository` 或 `gateway` 新增抽象
3. `infrastructure/biz/<domain>/model` 新增 `*DO`
4. `infrastructure/biz/<domain>/mapper` 新增 `*Mapper`
5. `infrastructure/biz/<domain>/repository` 新增 `*RepositoryImpl`
6. 仅复杂 SQL 时，再补 `src/main/resources/mapper/<domain>` 下的 XML

重点检查：

- domain 模型不带持久化实现细节
- 新能力先归属到明确的领域模型；若不属于当前模型职责，优先拆模型或补领域服务，不要强塞
- infrastructure impl 实现的是 domain 抽象，不是 app 私有接口
- app 只依赖抽象能力，不依赖 DO/Mapper
- MySQL 常规表访问必须使用 MyBatis-Plus，参考 `DO + Mapper extends BaseMapper + RepositoryImpl extends ServiceImpl<Mapper, DO>` 的写法
- 对类似 `queryById`、`queryByTableName`、分页查询、批量保存这类场景，优先使用 `lambdaQuery()`、`LambdaQueryWrapper`、`saveBatch()`、`updateBatchById()`
- 不要因为“习惯”就先补 XML mapper；只有复杂 SQL 再退回 XML
- 建表 SQL 默认补以下约束：
  - 非计算型数值字段优先用无符号类型
  - JSON 内容优先用 `json`
  - 尽量不用 `text`
  - 小枚举字段优先考虑 `tinyint unsigned`
  - 默认补 `version int unsigned`
  - 若存在登录用户参与，再补 `create_by` / `update_by` JSON 字段
  - 代码注释、表注释、SQL 注释尽量使用中文
- 新增代码默认补中文类注释和方法注释，至少说明用途与参数含义
- mock 数据优先集中到 provider / fixture / mock package，避免散落在业务编排代码里
- 业务阈值、状态码、固定文案和分值等级优先抽常量或枚举，不直接写魔法数

## 5. 判断代码应该放哪里

快速判断：

- “这是 HTTP 入参还是返回？” -> adapter 或 client/openapi
- “这是内部接口契约吗？” -> `client`
- “这是第三方公开契约吗？” -> `client-openapi`
- “这是业务编排吗？” -> `app`
- “这是领域实体、状态、仓储抽象吗？” -> `domain`
- “这项能力真的属于当前领域模型吗？” -> 先确认模型边界，再决定是否复用当前 `biz/<domain>`
- “这是数据库/Mongo/Redis/HTTP/Camunda 实现吗？” -> `infrastructure`
- “这是启动装配吗？” -> `start`

## 6. 基础能力统一约束

- 生成后端代码时，默认先沿用项目里现有的一套 JSON、日期时间、工具类、对象转换和通用封装，不要并行引入第二套。
- 如果项目已经统一使用某个 `ObjectMapper`、某套日期 API、某类字符串或集合工具，新增实现应保持一致。
- 新增同类基础能力前，先判断能否通过现有封装扩展解决；只有明确不能复用时，才允许补新方案。

## 7. 严格交付门禁

- 新增管理端/前端接口时，Controller 必须放在 `adapter/controller/<domain>`，并补 `@Tag`、`@Operation`；路径参数和查询参数尽量补 `@Parameter`。
- DTO / Request / Response / Cmd / Qry / DO 字段必须补中文 JavaDoc。
- DTO / Request / Response / Cmd / Qry 等对外契约对象必须补 `@Schema`，并通过 JSR 注解表达必填、长度、范围、格式和默认值约束。
- 请求体参数使用 `@Valid @RequestBody`；查询对象使用 `@Valid @ModelAttribute` 或等价校验方式。
- 简单数据对象必须使用 Lombok `@Data`；全新项目不要手写 getter/setter。
- MySQL 常规表访问必须使用 `DO + Mapper extends BaseMapper + RepositoryImpl extends ServiceImpl<Mapper, DO>`；不要用 `JdbcTemplate` 实现常规 CRUD、条件查询或分页。
- DO 必须补 `@TableName`、主键补 `@TableId`，字段补中文 JavaDoc。
