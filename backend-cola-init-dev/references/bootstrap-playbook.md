# COLA 新项目初始化流程

## 1. 先收敛输入

至少确认：

- 根工程名 `project_name`
- 模块前缀 `module_prefix`
- 基础包名 `base_package`
- 输出目录
- 是否启用 `adapter-backend`
- 是否启用 `client-openapi`

默认值：

- `base_package = com.data1.<module_prefix>`
- `group_id = base_package`
- `version = 1.0.0-SNAPSHOT`
- `java_version = 17`
- `spring_boot_version = 3.2.4`
- `application_class = <ModulePrefix>Application`
- `ai_tool` 优先按用户当前使用的 AI Coding 工具推断；可选 `codex`、`cursor`、`claude-code`、`antigravity`
- `backend-cola-dev` 按 `ai_tool` 初始化到目标项目对应的 skills 目录

额外约束：

- 若用户给出的 `base_package` 不以 `com.data1` 开头，默认改写回 `com.data1` 体系并在交付说明里显式标注
- 不要写死安装到 Codex 目录；若当前工具无法判断，先在确认包中说明默认按 `codex` 处理，或让用户补充 AI Coding 工具

## 2. 优先给初始化确认包

在真正生成代码前，先用简短确认包收口，格式建议包含：

- 目标目录
- 根工程名
- 模块列表
- 基础包名
- Java / Spring Boot 版本
- 是否沿用默认 `com.data1` 基础包
- 当前 AI Coding 工具与 `backend-cola-dev` skill 的目标安装目录
- 是否使用默认 parent/BOM 策略
- 生成后下一步打算补什么

如果用户没有反对，就继续生成。

## 3. 生成的最小骨架应满足什么

最低要求：

- 根 `pom.xml` 聚合所有模块
- 必备模块为 `adapter / client / app / domain / infrastructure / start`
- 有一条贯通示例链路证明依赖方向正确
- `start` 能作为 Spring Boot 启动入口
- 目标项目默认带当前 AI Coding 工具可识别的 `backend-cola-dev` skill
- 可选模块按需生成，不默认强加

## 4. 初始化阶段的默认策略

### 技术策略

- 用 Maven 多模块
- 用 Spring Boot 作为启动与 Web 容器基础
- 基础包默认使用 `com.data1.*`
- 不默认绑定私有 parent、公司内部 BOM、内部 starter
- 默认不接 MQ、Redis、注册中心

### Lombok 策略

- `*-client` 模块引入 Lombok（`scope=provided`，版本由 Spring Boot 管理）
- DTO 等 POJO 类默认使用 `@Data`、`@NoArgsConstructor`、`@AllArgsConstructor`

### 数据库策略

- 默认引入 JDBC 依赖（`spring-boot-starter-jdbc` + HikariCP）
- 默认引入 p6spy 和 MySQL 驱动，但仅在 dev profile 下激活
- `DataSourceAutoConfiguration` 默认排除，无数据库配置时不报错
- dev 环境通过 `@Profile("dev")` 的 `DevDataSourceConfig` 创建 DataSource
- 实际连接地址和账号密码按项目替换 `application-dev.yaml` 中的占位值
- ORM 框架（MyBatis-Plus 等）不在初始化阶段引入，按实际需求后续补充

### 分层策略

- `client`：接口与 DTO
- `app`：编排实现
- `domain`：领域抽象
- `infrastructure`：基础设施实现
- `adapter`：外部入口
- `start`：启动装配

### 日志策略

- 默认基于 Logback，参考 `<cola-backend-app>` 的日志体系
- 生成 `logback-spring.xml` 主配置 + 5 个子配置（application、controller、colaCatch、httpclient、p6spy）
- 主配置中子文件使用 `optional=”true”` 加载，避免缺少某个文件时启动报错
- 日志路径为 `${user.home}/${project_name}/logs`
- 通过 `springProfile` 区分 local/dev/beta/prod 环境，不同环境不同日志级别

### 样例策略

- 只放”健康检查”示例
- 样例代码以展示分层协作和依赖关系为目标
- 不把样例命名成具体业务域，避免误导后续项目

## 5. 生成后建议立刻补的内容

- 替换公司统一 parent/BOM
- 增加代码格式化、检查和 CI 约束
- 明确首个业务域名称，替换示例 `health` 包
- 确认 `backend-cola-dev` 已被初始化到当前 AI Coding 工具对应的项目 skills 目录
- 替换 `application-dev.yaml` 中的数据库连接地址和账号密码为真实值
- 如需 MyBatis-Plus、Redis、MQ、Camunda 等，按实际技术栈扩展
- 如果需要对外接口，再决定是否保留 `client-openapi`

## 6. 常见风险

- `module_prefix` 和 `project_name` 取值不一致，导致模块名和包路径风格混乱
- `base_package` 没有按 `com.data1` 统一，后续大量重构
- 初始化阶段加入过多依赖，脚手架反而不可复用
- 只生成模块目录不生成示例代码，导致后续使用者看不懂依赖方向
- 新项目没有按当前 AI Coding 工具把 `backend-cola-dev` 带进去，后续协作时又重复解释一遍 COLA 约定
- 把 `adapter-backend` 和 `client-openapi` 默认生成为必选，导致脚手架过重
