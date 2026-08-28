# YAML 测试框架参考

本文档是 api-test YAML 框架的完整 DSL 参考。仅在当前仓库使用该框架时阅读。

---

## 1. 框架概览

核心组件：

| 组件 | 作用 |
|---|---|
| `ScenarioRunner` | 解析 YAML，执行 `setup -> test_cases -> teardown` |
| `VariableResolver` | 解析 `{{var}}`、内置变量、嵌套路径、默认值 |
| `Assertion` | 基于 JSONPath 执行断言 |
| `HttpClient` | 发 HTTP 请求，携带认证并记录 `trace-id` |
| `DbClient` | 查询 / 修改 MySQL 与 MongoDB |
| `LogViewer` | 基于 `trace-id` 追服务日志 |

框架支持两种主要测试形态：
- 场景级 `config.api_path + test_cases[].input` 的单入口多分支模式
- `test_cases[].steps` 的多步骤串联模式

---

## 2. 场景生命周期

### 2.1 标准生命周期

框架按下面顺序执行：

```text
scenario.variables
-> scenario.setup
-> test_case.variables
-> test_case.setup
-> auto api request 或 test_case.steps
-> test_case.teardown
-> scenario.teardown
```

### 2.2 关键语义

- `scenario.setup` 先执行，默认允许 `ignore_errors: true` 的步骤失败后继续。
- `test_case.setup` 失败会让该 case 失败。
- 每个 `test_case` 会保存进入前的上下文，结束后恢复（`register` 写入的变量除外）。
- `scenario.teardown` 无论成功失败都会执行，且按 `ignore_errors=True` 兜底。
- 如果场景没有 `test_cases`，框架会回退执行顶层 `steps`，并包装成一个默认 case。
- `config.api_path` 存在时，框架会自动把每个 `test_case` 作为一次 POST 请求执行。
- `config.debug_mode: true` 时，自动请求体会额外注入 `debug: true`。

### 2.3 两种主模式

单入口多分支：

```yaml
config:
  api_path: /api/v1/workOrder/v2/create
  debug_mode: true

test_cases:
  - name: 核心分支
    input:
      recordId: "{{record_id}}"
    expect:
      - path: $.success
        equals: true
```

多步骤串联：

```yaml
test_cases:
  - name: 生命周期
    steps:
      - name: 创建
        action: http_request
        config:
          method: POST
          path: /api/v1/demo/save
```

---

## 3. Action 完整参考

当前框架内置 10 种 action。

### 3.1 `http_request`

用途：显式发接口请求。

常用字段：
- `method`: `GET|POST|PUT|DELETE`
- `path`
- `params`
- `headers`
- `auth`
- `service`: 指定目标服务（如 `bill`），不写时默认走 `<prefix>-desk`
- `base_url`
- `body`
- `input`
- `data_file`
- `files`

示例：

```yaml
- name: 查询列表
  action: http_request
  config:
    method: GET
    path: /api/v1/demo/page
    params:
      pageNum: 1
      pageSize: 10
```

### 3.2 `db_query`

用途：查询 MySQL 做白盒验证。

字段：
- `type`: 当前只支持 `mysql`
- `sql`
- `service`

示例：

```yaml
- action: db_query
  config:
    type: mysql
    sql: SELECT * FROM demo WHERE id = {{demo_id}}
```

### 3.3 `db_execute`

用途：执行 MySQL 或 MongoDB 修改。

MySQL 字段：
- `type: mysql`
- `sql`
- `service`

MongoDB 字段：
- `type: mongodb`
- `collection`
- `operation: deleteMany|deleteOne|insertOne|updateMany`
- `query`
- `document`
- `update`
- `service`

### 3.4 `db_ensure`

用途：幂等准备 MySQL 数据，不存在则插入，存在则复用。

字段：
- `table`
- `match`
- `defaults`

说明：
- 当前实现走默认 MySQL 连接，不支持 `service` 切换（源码限制，后续可扩展）

示例：

```yaml
- action: db_ensure
  config:
    table: demo_config
    match:
      cid: "{{tenant_id}}"
      config_key: "demo"
    defaults:
      config_value: "{}"
```

### 3.5 `db_delete`

用途：按条件删除 MySQL 数据。

字段：
- `table`
- `where`

说明：
- 当前实现走默认 MySQL 连接，不支持 `service` 切换（源码限制，后续可扩展）

### 3.6 `check_response`

用途：复用上一步响应。

字段：
- `source`: 默认 `previous`，也可指定已注册变量名

### 3.7 `wait`

用途：等待异步副作用。

字段：
- `seconds`

### 3.8 `log`

用途：打印调试信息。

字段：
- `message`

### 3.9 `include`

用途：复用共享步骤。

字段：
- `path`
- `key`

说明：
- `key` 存在时，读取目标 YAML 的某个顶层步骤块
- `key` 不存在时，目标文件必须直接是步骤列表，或包含顶层 `steps`

### 3.10 `send_email`

用途：发送测试邮件。

字段：
- `to`
- `subject`
- `body`

前提：
- `config/env.yaml` 中已配置 `email_test`

---

## 4. 变量系统

### 4.1 内置变量

框架自带 8 个内置变量：

| 变量 | 含义 |
|---|---|
| `{{uuid}}` | 8 位随机串 |
| `{{uuid_full}}` | 完整 UUID |
| `{{timestamp}}` | 秒级时间戳 |
| `{{timestamp_ms}}` | 毫秒级时间戳 |
| `{{now}}` | ISO 时间 |
| `{{date}}` | `YYYY-MM-DD` |
| `{{time}}` | `HH:MM:SS` |
| `{{datetime}}` | `YYYY-MM-DD HH:MM:SS` |

### 4.2 运行时注入变量

框架初始化时还会注入：

| 变量 | 来源 |
|---|---|
| `{{base_url}}` | 默认服务 base_url |
| `{{bill_mgmt_base_url}}` | `bill` 服务 base_url |
| `{{active_env}}` | 当前环境前缀 |
| `{{tenant_id}}` | Token 中的租户；若无则回退到 `default_tenant_id` |
| `{{user_id}}` | Token 中的用户 ID |

### 4.3 变量语法

支持：
- 普通变量：`{{tenant_id}}`
- 嵌套路径：`{{user.profile.name}}`
- 数组索引：`{{items[0].id}}`
- 默认值：`{{missing_var|default_value}}`

注意：
- 缺少变量且没有默认值时，框架会直接失败
- 纯变量字符串会保留原始类型；嵌入更长字符串时会被转成字符串

例子：

```yaml
tenantId: "{{tenant_id}}"
name: "demo_{{uuid}}"
fallback: "{{missing_var|beta}}"
```

### 4.4 变量作用域

- `scenario.variables`：整个场景可见
- `test_case.variables`：当前 case 可见，case 结束后恢复
- `step.variables`：当前 step 可见，step 结束后恢复
- `register`：写入全局上下文，后续步骤可继续使用

### 4.5 列表中的变量引用

列表里要保留变量替换时，优先显式写成字符串：

```yaml
ids: ["{{id_1}}", "{{id_2}}"]
```

这样更稳定，也更符合现有 case 的常见写法。

### 4.6 `register` 与 `register_path`

```yaml
- action: db_query
  config:
    type: mysql
    sql: SELECT id FROM demo LIMIT 1
  register: demo_id
  register_path: $[0].id
```

规则：
- `register` 指定变量名
- `register_path` 指定从完整响应中取值
- 默认 `register_path` 是 `$.data.data`
- 如果想取整个返回结果，可写 `register_path: $`

---

## 5. 断言体系

### 5.1 支持的断言操作符

| 操作符 | 说明 |
|---|---|
| `equals` | 完全相等 |
| `not_null` | 非空 |
| `not_empty` | 非空值 |
| `matches` | 正则匹配 |
| `contains` | 包含 |
| `min` | 最小值 |
| `max` | 最大值 |
| `length` | 长度等于 |
| `min_length` | 最小长度 |
| `max_length` | 最大长度 |
| `in` | 枚举集合 |
| `type` | 类型检查 |
| `message` | 自定义错误消息 |

### 5.2 JSONPath 能力

断言路径支持：
- `$.key`
- `$.key.subkey`
- `$.array[0]`
- `$.array[*].id`
- `$.array.length()`
- `$.array.size()`

### 5.3 `expect` 和 `register_path` 不在同一层

这是最容易被写错的点。

- step 级 `expect` 断言时，如果响应是 HTTP 包装体且包含 `data`，框架会先下钻到 `response.data`
- `register_path` 取值时，始终基于完整响应包装体

所以同一步里出现下面这种写法是正常的：

```yaml
expect:
  - path: $.data.token
    not_empty: true
register: link_token
register_path: $.data.data.token
```

### 5.4 自动接口模式下的断言

当使用 `config.api_path + test_cases[].input` 时：
- `expect` 也是基于 `response.data` 断言
- `branches` 也是基于 `response.data` 判断和断言

### 5.5 框架层参数校验异常

遇到 `@NotNull`、`@NotBlank` 等框架拦截错误时：
- 响应可能不带标准业务包装，或结构与正常成功响应不同
- 先看真实响应结构，再决定断言路径
- 不要机械断言 `$.success: false`
- 优先断言状态码、错误码或错误消息

常见写法示例：

```yaml
expect:
  - path: $.code
    equals: 400
  - path: $.message
    contains: "不能为空"
```

---

## 6. 数据准备与请求组装

### 6.1 请求体优先级

`_prepare_request_data` 的优先级如下：

0. 对 `http_request`，优先从 `step.config` 读取 `body/input/data_file`；没有时才回退 step 顶层字段
1. 若存在 `data_file`：先加载 JSON 文件
2. 再把 `input` 合并到 `data_file`
3. 再应用 `dataOverrides`
4. 再处理特殊的 `commitResult` 合并
5. 若没有 `data_file` 且显式给了 `body`：直接使用 `body`
6. 否则使用 `input`

### 6.2 `body / input / data_file / dataOverrides`

推荐：
- `body`：请求结构不复杂时直接写
- `input`：单入口多分支或小范围字段变化
- `data_file`：大请求体样本
- `dataOverrides`：在样本上做局部改动

示例：

```yaml
data_file: data/create-order-one-content.json
input:
  recordId: "{{record_id}}"
  dataOverrides:
    "idpResult.idpResult[*].commitResult.船公司": "MSK"
```

### 6.3 `dataOverrides` 路径

支持：
- `field`
- `parent.child`
- `array[0]`
- `array[*].field`

### 6.4 `params`

框架当前对 `GET / POST / PUT / DELETE` 都支持 `params` 透传。

结论：
- 现在应优先按正常 `params` 写法表达查询参数
- 框架对所有 HTTP method 均已在底层传递 `params=params`，无需担心丢失
- 旧 case 里把参数直接拼到 `path` 的方式只作为遗留兼容，不应继续作为默认推荐

### 6.5 文件上传

`files` 支持相对路径和绝对路径，运行时会解析为绝对路径后上传：

```yaml
config:
  method: POST
  path: /api/v1/demo/import
  files:
    file: data/import.xlsx
```

### 6.6 不要为了测试去扭曲服务端契约

如果发现当前测试 payload 和真实 DTO / 调用方不一致：
- 默认判断为 case 有问题
- 优先修测试输入
- 不要因为测试历史包袱，反向要求服务端兼容错误结构

---

## 7. 条件执行

### 7.1 `when` / `unless`

step 级条件目前只支持"变量名是否为真"这种轻量模式。

示例：

```yaml
- name: 删除规则
  action: http_request
  config:
    method: POST
    path: /api/v1/demo/remove/{{rule_id}}
  when: rule_id
```

语义：
- `when: rule_id`：上下文里 `rule_id` 为真时执行
- `unless: has_error`：上下文里 `has_error` 为真时跳过

### 7.2 `branches`

`branches` 用于自动接口模式下的条件断言。

`when` 当前支持：
- `equals`
- `not_null`
- `contains`
- `matches`

示例：

```yaml
branches:
  - when:
      path: $.debugData.matchType
      equals: CARRIER_EXACT
    then:
      - path: $.debugData.followerUserId
        not_null: true
```

---

## 8. 环境配置

### 8.1 `env.yaml` 结构

当前框架按"环境前缀 + 服务名"的平级结构解析：

```yaml
environments:
  local-desk:
    base_url: "http://localhost:8066/cube-control-desk"
    db_host: "localhost"
    db_port: 3306
    db_user: "root"
    db_password: "pwd"
    db_name: "cube-control-desk"
    mongo_uri: "mongodb://localhost:27017/cube-works"
    log_path: "/data/server-logs/cube-control-desk/info.log"

  local-bill:
    base_url: "http://localhost:8076/cube-bill-mgmt"
    log_path: "/data/server-logs/cube-bill-mgmt/info.log"

active_env_prefix: local
default_tenant_id: 103007
```

### 8.2 环境解析规则

- `active_env_prefix` 是当前规范字段
- `active_env` 是兼容旧写法的别名
- 默认服务解析到 `<prefix>-desk`
- `service: bill` 解析到 `<prefix>-bill`
- `--env beta` 传的是环境前缀，而不是完整环境名

说明：`desk` / `bill` 是当前约定的服务后缀，其他项目可按需定义不同后缀。框架只关心 `<prefix>-<suffix>` 的组合规则，不绑定具体服务名。

### 8.3 环境级能力

每个服务配置可单独定义：
- `base_url`
- `db_*`
- `mongo_uri`
- `log_path`
- `auth`

另外还支持全局：
- `email_test`
- `token_api`
- `auth.token`

---

## 9. 高频实操坑点

### 9.1 `register_path: $` 适合 DB 原始结果

如果你需要整行或整组 DB 结果：

```yaml
register: rows
register_path: $
```

如果只取第一行第一列：

```yaml
register: first_id
register_path: $[0].id
```

### 9.2 `check_response` 复用的是上一步完整响应

适合二次断言，避免重复请求。

### 9.3 step 变量是临时的，register 是持久的

- `step.variables` 只在当前步骤生效
- `register` 写入后会保留在上下文中，供后续步骤使用

### 9.4 `include` 失败会中断当前流程

被 include 的任一步失败，当前 `include` step 会失败。
因此共享文件应该尽量保持幂等和可重复执行。

### 9.5 Debug 模式先看真实结构

不要凭记忆写断言路径。先确认：
- Request Body
- Response Body
- Registered Values
- `trace-id`

### 9.6 `ignore_errors` 控制失败是否中断

- setup / teardown 步骤可设置 `ignore_errors: true`，失败后继续执行
- 适合清理脏数据、非关键前置准备等场景
- 不要在正文测试步骤上滥用，否则会掩盖真实失败

### 9.7 历史妥协写法不要继续复制

以下写法默认视为遗留：
- `$.code in [400, 500]`
- 错误 payload 驱动服务端兼容
- 只看接口成功，不验证关键副作用
