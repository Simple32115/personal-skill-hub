# Control API Test Reference

本 reference 只适用于当前仓库的 Control `api-test` 框架。

只有在下面条件成立时才应继续读取这份 reference：
- 仓库中存在 `api-test/scenarios/`
- 场景涉及 `desk` / `bill` 两类服务
- 需要理解 Control 业务模块、租户语义或业务专属测试模式

通用测试方法、通用 DSL、变量系统、断言体系、环境结构，统一以主 [SKILL.md](../SKILL.md) 为准。

---

## 1. Control 场景的真实模块分布

当前仓库里可见的主要场景族如下：

| 模块 | 主模式 | 说明 |
|---|---|---|
| `allocation` | `api_path + input + dataOverrides` | 同一入口多分支命中，常配合 `include` |
| `clean` | `api_path + input + data_file` | 用 JSON 样本驱动清洗验证 |
| `clean_history` | 配置 + 逻辑拆分 | 历史清洗规则验证 |
| `clean_priority` | 配置 + 逻辑拆分 | 优先级规则验证 |
| `entrusted` | `steps` CRUD | 显式增删改查和 DB 验证 |
| `third` | `steps` CRUD | 第三方基础配置接口 |
| `bill-mgmt` | `steps + service: bill` | 运营平台配置与业务流转，显式 `cid` 很多 |
| `bill-mgmt/record` | `steps + service: desk` | 前台记录与展示逻辑 |
| `similar` | 专项场景 | 依赖特定历史数据或环境语义 |
| `shared` | 公共 setup | 用于 `include` 复用 |
| `form` | 当前基本空白 | 暂未形成稳定模式 |

写新 case 时，不是复制现有文件，而是先识别：
- 这是成熟模式，还是历史妥协
- 这是通用写法，还是因为 Control 的服务模型必须这么写

---

## 2. `desk` 和 `bill` 的租户语义必须分开

### 2.1 `desk`

`desk` 是客户前台产品，登录态通常自带租户属性。

默认规则：
- 接口层通常不需要显式传业务 `cid`
- 优先使用 `{{tenant_id}}` 表示当前登录租户
- SQL / 清理 / 白盒校验尽量带 `cid = {{tenant_id}}`
- 若故意跨租户访问，应把它定义成隔离或权限专项 case

### 2.2 `bill`

`bill` 是运营平台，登录账号不天然等于业务数据所属租户。

在 `bill` 中要分两类理解：

| 类型 | 规则 |
|---|---|
| 平台配置 / 租户管理接口 | `cid` 往往是显式业务参数，应体现在请求里 |
| 业务数据流转接口 | 即使请求不传 `cid`，setup 造出来的记录也必须显式带 `cid` 且链路一致 |

建议：
- 使用 `biz_cid`、`config_cid`、`target_cid` 这类变量名
- 不要把 `{{tenant_id}}` 误当成 `bill` 的业务租户
- MySQL、Mongo、HTTP 请求语义中的 `cid` 必须一致

### 2.3 什么时候允许写死 `cid`

可以，但要说明原因：
- `bill` 平台配置依赖稳定测试租户
- 某些历史场景依赖固定种子数据
- 专项脚本依赖特定业务租户

同时必须做到：
- 在描述或注释里说明为什么不能抽象成 `{{tenant_id}}`
- 清理 SQL / Mongo 条件严格限定到这个 `cid`

---

## 3. Control 专属测试模式

### 3.1 `allocation`

特点：
- 核心是单入口、多分支命中
- 常用 `config.api_path + input + dataOverrides`
- setup 高度依赖 `include`
- 断言常落在 `debugData`

推荐：
- 每个 case 聚焦一种规则命中或一种回退路径
- 不要把规则测试写成长串 CRUD
- 修改 `commitResult` 或嵌套字段时优先用 `dataOverrides`

### 3.2 `clean` / `clean_history` / `clean_priority`

特点：
- 以 `data_file` 样本驱动为主
- 重点是清洗、推导、优先级结果
- 对输入结构稳定性要求高

推荐：
- 优先维护基础样本 + 局部覆盖
- 复杂数组改动失败时，直接拆专用数据文件

### 3.3 `entrusted` / `third`

特点：
- 典型 CRUD
- 适合 `steps` 串联
- 常配 DB 白盒校验

推荐：
- 用 `register` 贯穿 create -> query -> update -> delete
- 列表接口若排序不稳定，优先以 DB 校验为准

### 3.4 `bill-mgmt`

特点：
- 明确 `service: bill`
- 大量业务记录显式 `cid`
- MySQL / Mongo / API 常同时参与

推荐：
- 一开始就确定 `biz_cid` 或 `config_cid`
- 同一 case 中所有业务主体的 `cid` 保持一致
- 不要把 `bill` 的登录上下文误用成业务租户

### 3.5 `similar`

特点：
- 可能依赖历史脚本、固定租户、稳定样本数据

推荐：
- 若显式写死 `tenantId` / `cid`，必须说明原因
- 明确区分"脚本功能验证"和"普通业务验收"

### 3.6 新增模块时

- 先在 §1 的模块表中确认是否有相近模块可沿用模式
- 优先使用 `steps` CRUD 或 `api_path + input`，不要创造新模式
- 如果需要新模式，应先在 SKILL.md 的框架章节确认是否有足够 action 支撑

---

## 4. Control 专属模板

### 4.1 `bill` 平台配置类

```yaml
variables:
  config_cid: 999999

test_cases:
  - name: bill 配置测试
    steps:
      - name: 新增配置
        action: http_request
        config:
          service: bill
          method: POST
          path: /api/v1/bl/tenant/agentConfig/save
        input:
          cid: "{{config_cid}}"
```

### 4.2 `bill` 业务流转类

```yaml
variables:
  biz_cid: 295
```

要求：
- setup 造出来的 `mail_record`、`work_order`、`entrusted_info`、Mongo 快照等主体数据统一使用 `biz_cid`

### 4.3 `allocation` 单入口规则命中

```yaml
config:
  api_path: /api/v1/workOrder/v2/create
  debug_mode: true

test_cases:
  - name: 船司精确命中
    data_file: data/create-order-one-content.json
    input:
      recordId: "{{record_id}}"
      dataOverrides:
        "idpResult.idpResult[*].commitResult.船公司": "MSK"
    expect:
      - path: $.success
        equals: true
    branches:
      - when:
          path: $.debugData.matchType
          equals: CARRIER_EXACT
        then:
          - path: $.debugData.followerUserId
            not_null: true
```

---

## 5. Control 专属检查项

提交前至少确认：

1. `desk` 和 `bill` 的租户语义没有混用。
2. `bill` 的 MySQL / Mongo / 请求 `cid` 一致。
3. 固定 `cid` 的场景已经解释原因，并限定了清理范围。
4. `allocation` / `clean` 类规则场景没有被强行写成冗长 CRUD。
5. `bill-mgmt` 场景显式写了正确的 `service`。
6. 遗留妥协写法没有继续复制到新 case。

---

## 6. Control 回归入口约定

当前 Control 仓库的 `api-test` 回归入口约定如下：

- `./run_tests.sh --all` 应同时覆盖：
  - `scenarios/**/*.yaml`
  - 纳入回归范围的 `tests/dev/test_*.py`
- `pytest tests/ -v` 应作为另一条完整回归入口，同时收集 YAML 包装测试和 Python 白盒测试
- 模板、示例、临时调试文件不应被自动纳入全量回归；需要通过目录、命名或显式排除控制

当前项目的 Python 回归收集规则说明：
- 纳入范围：`tests/dev/test_*.py`
- 默认排除模板：`tests/dev/test_dev_sample.py`
- 如果某个 Python case 只是临时调试，不应进入上述收集范围
