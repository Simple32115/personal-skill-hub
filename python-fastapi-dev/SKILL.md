---
name: python-fastapi-dev
description: Python/FastAPI 后端服务开发规范。用于实现、审查、测试或排查基于 FastAPI、Pydantic、Pydantic Settings、pytest、HTTP API、同步或异步客户端、数据库 ORM/SQLAlchemy、Redis/缓存、队列、健康检查、配置、日志、错误映射和部署安全代码的 Python 后端应用；尤其适用于需要整理分层结构、用 ORM 操作数据库、隔离真实环境测试、设计通用文件/存储/ID 能力的场景。
---

# Python FastAPI 开发规范

## 概览

这个 skill 用于 Python/FastAPI 后端服务开发。它是通用工程规范：如果项目已有更具体的业务或领域 skill，先遵守领域 skill；再用本 skill 处理 FastAPI 实现、分层、ORM 数据访问、测试、配置和运行时工程规范。

## 优先读取

改代码前，先理解本地项目结构：
- `README.md`、`pyproject.toml`、`requirements.txt`、锁文件，以及项目已有的运行和测试命令。
- FastAPI 应用入口、应用工厂、路由、依赖注入、中间件、异常处理器和健康检查接口。
- 配置层，尤其是 Pydantic Settings、`.env.example`、环境 profile 和密钥加载方式。
- 现有测试、fixtures、客户端 fake，以及集成测试或冒烟测试标记。

项目已有框架布局时，沿用现有目录结构和命名；不要另起一套并行风格。

## 路由优先级

- 如果领域或项目 skill 已定义业务契约、响应包装、SQL 约定或部署规则，先遵守该 skill。
- 本 skill 负责 Python/FastAPI 工程实现：路由、Pydantic 模型、settings、测试、健康检查、外部客户端、缓存、数据访问和服务边界。
- 如果应用没有专属领域 skill，Python/FastAPI 工作默认命中本 skill，而不是走泛用跨应用 fallback。

## 推荐分层

优先让调用方向保持清晰：`api -> service/usecase -> domain -> repository/provider -> db/external`。

- `api`：只处理 HTTP 输入、依赖注入、认证上下文、状态码和响应映射；不要放业务规则或数据库细节。
- `app`：放 FastAPI 应用装配、lifespan、startup/shutdown、启动检查和全局依赖初始化。
- `core`：放配置、日志、错误基类、上下文、通用常量等跨层基础能力；不要反向依赖业务模块。
- `domain` 或按领域命名的包：放领域模型、枚举、校验规则和业务语义，避免依赖 FastAPI 与数据库客户端。
- `service` / `usecase`：编排业务流程、事务边界、缓存策略和外部依赖调用；不要直接拼 SQL。
- `db`：放数据库 client/session、schema/table、repository；repository 层是数据库访问边界。
- `storage`、`ids`、`metadata` 等通用能力：作为独立领域模块管理，避免被 RAG、订单、商品等具体业务前缀污染。
- `scripts`：放本地运维、真实环境 smoke、数据修复或一次性验证脚本；脚本可以更贴近基础设施，但要避免污染应用运行时代码。
- `utils`：只放真正通用且无业务语义的小工具；历史导入兼容可以放 shim，但新代码不要继续扩散旧路径。

整理结构时，先迁移到清晰层次，再保留必要的兼容导入 shim，随后更新 README、`pyproject.toml` 的 first-party 配置和测试引用。

## ORM 与数据库访问

应用内数据库操作尽量使用 ORM 或框架化 SQL API。对于 SQLAlchemy 项目，优先使用 ORM model 或 Core `Table`、`select()`、`insert()`、`update()`、`delete()`、session/connection expression，不要在 repository/service 中手写 SQL 字符串。

允许手写 SQL 的边界：
- DDL、migration、索引、表注释、数据库扩展能力或厂商特有语法。
- 健康检查中的最小探测，例如 `SELECT 1`。
- 真实环境 smoke、一次性数据检查或运维脚本。
- 框架无法安全表达的数据库原子操作、锁、upsert 或特定 hint；要把原因收敛在 `db` 基础设施模块中。

Repository 规则：
- repository 返回领域记录或持久化 DTO，不直接返回 API response schema。
- JSON/JSONB 字段优先用 SQLAlchemy 类型传递 dict/list，不要在业务层手动 dump/load 字符串。
- 事务由 service/usecase 或明确的 unit-of-work 边界管理，多步状态变更要保证一致性。
- 表结构通用能力不要绑定固定业务场景；具体场景通过配置、metadata JSON 或模板数据表达。
- 分布式 ID 要明确生成策略。需要业务语义、格式化 ID 或跨实例递增号段时，优先使用项目约定的 Leaf/segment 类能力，并在启动时自动 ensure 必要 biz_tag。

## 通用能力设计

- 文件、存储、ID、metadata 等应用内通用管理能力应独立建模，不要使用某个业务模块前缀命名。
- 文件模型引用存储模型；存储配置使用结构化 JSON，支持默认启用和动态加载。默认存储应在启动或首次使用时加载并缓存；上传未指定 storageId 时使用唯一默认存储，指定 storageId 时按配置加载并缓存。
- 对频繁查询、较少改动或性能敏感的数据，优先设计本地缓存、TTL 缓存或集中式缓存，并明确失效策略。
- 缓存键包含租户、环境、业务 tag 等必要维度，避免不同场景互相污染。

## 配置与健康检查

- 新增配置项应放入已有 settings 类，并同步更新 `.env.example`。
- 只有对本地开发安全的值才给默认值。生产必填值应尽早失败，并给出清晰配置错误。
- 健康检查和就绪检查可以检查本进程状态及可选依赖，但不得暴露密钥、DSN、token 或原始上游错误。
- 外部客户端、连接池和缓存生命周期应接入项目已有 startup/shutdown、lifespan 或依赖提供机制。
- 不要把真实 AK/SK、token、DSN 写进仓库文件；如用户明确确认开发环境可明文保存，也应优先写入本地环境或数据库配置，并在交付说明中标出边界。

## 数据与外部依赖

- 数据库、Redis、向量库、队列和 HTTP 客户端代码应放在 adapter、repository 或 provider 这类边界模块后面。
- 新增外部依赖时，优先复用项目已有 client、配置、重试、超时、日志和错误映射机制。
- 除非需求明确要求或项目已有迁移路径，否则不要擅自执行破坏性 DDL 或数据变更。
- 本地缺少依赖时，用 fake 或 monkeypatch 编写确定性测试，并在交付说明中明确真实环境验证是否已执行。

## 测试

- 优先补充聚焦的 pytest 覆盖：domain/service 写单元测试，API 行为用 FastAPI `TestClient` 或异步 HTTP client 测试，只有基础设施可用时才跑集成测试。
- 测试要诚实。如果 mock 替代了真实依赖，最终说明里要写清被 mock 的边界。
- 真实环境连通、写入清理、OSS/数据库 smoke 应放在脚本或显式 opt-in 测试中，不要让普通单测依赖真实 `.env` 或外部网络。
- 如果真实环境导致测试失败，优先隔离配置读取、改成 fake/monkeypatch，或把该用例移动到 smoke 脚本；不要让 CI/本地基础单测被偶发基础设施拖垮。
- 复用现有 fixtures 和项目测试命令。常见命令包括 `py -3 -m pytest`、`PYTHONPATH=src py -3 -m pytest`，或项目文档声明的命令。
- 改动涉及配置、健康检查、错误映射、缓存或可选上游失败时，要覆盖对应边界场景。

## 交付清单

最终回复应包含：
- 修改文件和行为影响。
- API、配置、依赖、缓存、ID 或 schema 契约变化。
- 测试命令和结果。
- 被 mock 的依赖边界，或未执行的真实环境验证。