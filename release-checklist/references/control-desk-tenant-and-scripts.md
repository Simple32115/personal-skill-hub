# Control-desk 租户映射与脚本同步

仅在 control-desk 仓库使用。本文件承载脚本目录、租户映射和脚本同步规则，不再重复通用 checklist 流程。

## 目录

- 租户 ID 映射表
- 脚本目录说明
- 脚本命名规则
- 脚本类型清单
- 脚本对比命令
- 脚本差异分析
- 必做输出
- 脚本头部注释格式

## 租户 ID 映射表

测试环境和生产环境的租户 ID 不同。脚本文件名后缀中包含的是该环境下的 tenantId。

| 租户名 | 测试环境 ID | 生产环境 ID | 生产测试 ID | 委托格式 |
|--------|------------|------------|-------------|----------|
| 上港长江 | 103046 | 106578 | 99969 | STANDARD_V2 |
| 天津外代 | 103007 | 273 | 2 | STANDARD_V2 |
| 君隆 | 103049 | 166 | | MH8 |
| *待补充* | 103078 | 10001 | | RELEASE_SPACE_FILLED |

> **生产测试 ID** 是该租户在生产环境中专门用于测试的租户实例，其脚本可包含 mock 逻辑，无需切换为正式对接。
> 同一租户在生产环境可能有多个 ID，对应不同的租户实例或子租户。
> 此表可能不完整；遇到未知 ID 时，应先从脚本头部注释提取租户名，再提示用户确认。

## 脚本目录说明

```text
cube-control-desk-biz/src/main/resources/
├── scripts/          # 测试环境脚本
└── scripts-prod/     # 生产环境脚本
```

## 脚本命名规则

### 通用脚本

不带租户 ID 后缀，所有租户共用：

```text
ENTRUSTED_STANDARD_V2_CLEAN_CONTENT_FIELDS.groovy
ENTRUSTED_STANDARD_V2_CONVERT_BOOKING_PARAM.groovy
ENTRUSTED_STANDARD_V2_GET_ENTRUSTED_INFO.groovy
EXPORT_ENTRUST_TO_EXCEL.groovy
IMPORT_SIMILAR_ORDER_FROM_EXCEL.groovy
BOOKING_REPORT_EMAIL_BODY_CONVERT.groovy
```

### 租户级脚本

文件名包含租户 ID 后缀 `_<tenantId>`：

```text
ENTRUSTED_STANDARD_V2_TENANT_POST_CLEAN_103046.groovy   -> 上港长江(测试)
ENTRUSTED_STANDARD_V2_TENANT_POST_CLEAN_106578.groovy   -> 上港长江(生产)
GENERATE_BOOKING_REMARK_103046.groovy                   -> 上港长江(测试)
GENERATE_BOOKING_REMARK_106578.groovy                   -> 上港长江(生产)
```

## 脚本类型清单

| 脚本类型前缀 | 功能 | 级别 |
|-------------|------|------|
| `ENTRUSTED_*_TENANT_POST_CLEAN_` | 租户级清洗后处理 | 租户级 |
| `ENTRUSTED_*_GET_ENTRUSTED_INFO` | 获取委托信息 | 通用 |
| `ENTRUSTED_*_CLEAN_CONTENT_FIELDS` | 内容字段清洗 | 通用 |
| `ENTRUSTED_*_CONVERT_BOOKING_PARAM` | 订舱参数转换 | 通用 |
| `ENTRUSTED_*_CONVERT_TO_SIMILAR_ORDER` | 转相似订单 | 通用 |
| `ENTRUSTED_*_GENERATE_WORK_ORDER_DETAIL` | 生成工单详情 | 通用 |
| `ENTRUSTED_*_YUNBA_CONVERTER` | 运吧数据转换 | 通用 |
| `ENTRUSTED_WORK_ORDER_ORDER_CREATED_HOOK_` | 工单创建后钩子 | 租户级 |
| `ENTRUSTED_WORK_ORDER_REVIEW_BEFORE_HOOK_` | 工单审核前钩子 | 租户级 |
| `GENERATE_BOOKING_REMARK_` | 生成订舱备注 | 租户级 |
| `SYSTEM_MAIL_SEND_HOOK_` | 邮件发送钩子 | 租户级 |
| `RELEASE_SPACE_FILLED_` | 放舱回填 | 租户级 |
| `BOOKING_REPORT_EMAIL_BODY_CONVERT` | 订舱报告邮件正文转换 | 通用 |
| `EXPORT_ENTRUST_TO_EXCEL` | 导出委托到 Excel | 通用 |
| `IMPORT_SIMILAR_ORDER_FROM_EXCEL` | 从 Excel 导入相似订单 | 通用 |

## 脚本对比命令

基于 control-desk 默认基线 `preview`，优先使用以下命令：

```bash
bash /Users/sky/.codex/skills/release-checklist/scripts/control-desk-script-sync.sh --base preview --repo <repo-root>
```

当脚本输出中存在 `待同步`、`生产缺失`、`生产独有变更` 或 `[待确认]` 时，再继续使用原始 diff 命令下钻：

```bash
git diff preview..HEAD --name-status -- cube-control-desk-biz/src/main/resources/scripts cube-control-desk-biz/src/main/resources/scripts-prod
git diff preview..HEAD --name-only -- cube-control-desk-biz/src/main/resources/scripts cube-control-desk-biz/src/main/resources/scripts-prod
```

对单个脚本对继续下钻：

```bash
git diff preview..HEAD -- <测试脚本路径>
git diff preview..HEAD -- <生产脚本路径>
```

必须使用 `--name-status` 判断 `A / M / D`，不要根据 diff 内容自行推断“新建还是修改”。

## 脚本差异分析

- 文件名含数字后缀 `_\d+`，视为租户级脚本。
- 否则视为通用脚本。

对于每个 `scripts/` 中变更的脚本：

1. 判断是通用还是租户级。
2. 如果是通用脚本，检查 `scripts-prod/` 中同名文件是否同步修改。
3. 如果是租户级脚本，通过映射表换算到生产脚本名，再检查是否同步。
4. 对需要同步的脚本，概述新增、修改、删除了什么逻辑。
5. 反向检查 `scripts-prod/` 中是否存在仅生产侧修改的脚本，并标记为 `生产独有变更`。

## 必做输出

生成 checklist 时，脚本部分至少输出两层内容。

### 1. 对应关系表

| 序号 | 测试脚本 | 生产脚本 | 租户 / 范围 | 同步状态 | 变更摘要 |
|------|----------|----------|-------------|----------|----------|
| 1 | `scripts/A.groovy` | `scripts-prod/A.groovy` | 全局 | 已同步 / 待同步 / 生产缺失 / 生产独有变更 | <一句话说明> |

必须逐条列出真实对应关系，不要只汇总成“存在若干脚本未同步”。

### 2. 详细差异

描述格式：

```text
<租户名><脚本功能简述>脚本<操作类型>：<变更内容概述>
```

示例：

- `上港清洗后处理脚本修改：新增货描字段标准化逻辑，生产脚本尚未同步`
- `天津外代 GENERATE_BOOKING_REMARK 脚本新建：测试环境已创建，生产环境缺失对应脚本`
- `通用 EXPORT_ENTRUST_TO_EXCEL 脚本修改：导出字段顺序调整，scripts-prod 已同步`

如果某个脚本在 `scripts/` 与 `scripts-prod/` 都改了，也要显式写 `已同步`，不要默认省略。

### 对应关系建立规则

- 通用脚本：`scripts/` 与 `scripts-prod/` 同名文件一一对应。
- 租户脚本：将测试 tenantId 替换为映射表中的生产 tenantId 后建立对应。
- 找不到映射表时：从脚本头部注释提取租户名，并标注 `[待确认]`。
- 如果测试脚本新增但生产脚本不存在：标记 `生产缺失`。
- 如果只有生产脚本发生改动：标记 `生产独有变更`，提示人工核实是否绕过了测试环境。
- 如果测试脚本和生产脚本都修改且逻辑一致：标记 `已同步`，仍然保留一条对应关系记录。

## 脚本头部注释格式

所有脚本都遵循统一的头部注释格式，可从中提取租户名和脚本功能：

```groovy
// =====================================================
// 描述: 租户 <租户名> 租户级别后处理脚本，在通用清洗后执行，用于添加租户定制化清洗逻辑
// 输入示例: {"result": {}, "record": {}, "tenantId": <id>, "entrustedCustomerCode": "TEST"}
// 可用变量:
//   - result: ShippingWorkOrderDetailDTO 对象（主脚本处理结果）
//   - record: IEntrustedRecord 对象（委托记录）
//   - tenantId: Integer 租户ID
//   - entrustedCustomerCode: String 委托客户代码
// 输出:
//   - 返回修改后的 ShippingWorkOrderDetailDTO 对象
// =====================================================
```
