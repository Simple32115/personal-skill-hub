# Control-desk 发布画像

仅在 control-desk 仓库使用。本文件集中描述 control-desk 的发布基线、模块语义、后台配置入口和通知链路检查点。

## 何时加载

出现以下任一特征时加载本文件：

- 默认基准分支是 `preview`
- 仓库中存在 `cube-control-desk-biz`
- 需要分析 `scripts/` 或 `scripts-prod/`
- 需要分析 `control-desk-admin` 的系统配置
- 变更涉及 `MsgTypeCodeStatus`、`NoticeManager`、`ReceiveOrderMsgParam`、`EntrustedNoticeManager`

## 仓库约定

- 默认基准分支：`preview`
- checklist 默认落盘目录：`doc/release-checklist/`
- 文件名默认格式：`checklist-<branch-name>.md`
- `<branch-name>` 取当前分支名，将 `/` 替换为 `-`
- 业务说明必须在同一文件中同时包含精简版和详细版，其他章节只保留一份

## 变更分类提示

按以下维度优先归类：

- Java 源码：重点区分 `component/` 下的通用组件与 `modular/` 下的业务或租户定制逻辑
- Groovy 脚本：`scripts/` 与 `scripts-prod/`
- SQL 文件：DDL、DML、回填脚本
- MyBatis XML 与实体类：字段、查询、映射变化
- 配置文件：应用配置、消息配置、模板或规则配置

## 平台级 vs 租户级判断

按优先级使用以下信号：

1. 脚本文件名是否包含租户 ID 后缀
2. Java 方法是否被租户级脚本直接调用
3. 代码位于 `component/` 还是 `modular/`
4. 注释或脚本头部描述

与脚本同步、租户映射相关的具体常量，参见 [control-desk-tenant-and-scripts.md](control-desk-tenant-and-scripts.md)。

## 脚本同步是独立必查项

对 control-desk，不要把脚本对比弱化成普通“配置变更”的一行说明。生成 checklist 时，必须在“配置与部署资产”章节中单列：

1. `脚本配置修改`
2. `系统配置修改`

其中 `脚本配置修改` 必须包含：

- `scripts/` 与 `scripts-prod/` 的对应关系表
- 每个脚本对的同步状态：`待同步`、`已同步`、`生产缺失`、`生产独有变更`
- 每个待同步脚本的差异摘要
- 无法建立映射时的 `[待确认]` 标记和推断依据

不要只写“有脚本需要同步”，而要写出“哪个测试脚本对应哪个生产脚本、差了什么、现在是什么状态”。

control-desk 推荐固定章节结构如下：

```markdown
## 运营后台配置

### 脚本配置修改
<对应关系表 + 详细差异>

### 系统配置修改
<配置项表 + 推断依据>
```

如果使用了通用模板中的“配置与部署资产”命名，也要在内容上等价映射到上述两个子章节，不要省略。

## 系统配置检查

生产环境配置可通过以下接口获取快照：

```text
GET https://control-desk-admin.1datatech.net/control-desk-admin/api/v1/system/config?pageNum=1&pageSize=10&code=clean
```

常见需要关注的信号：

- Java 代码新增或修改 cleaner 枚举、实现或注册逻辑
- Groovy 脚本开始引用新的 cleaner 名称
- 字段清洗、回填、转换逻辑发生变化

如果代码里能看出“需要配置”但不能确定完整配置，先把推断依据写进 checklist，再标注 `[待确认]`。

## 通知机制完整性检查

当检测到 `MsgTypeCodeStatus` 或其他消息类型枚举新增值时，额外检查：

1. 是否需要插入 `sys_notify_type` 等配置表
2. `NoticeManager` 的 `defaultCodes` 是否包含新 code
3. `ReceiveOrderMsgParam` 是否存在对应消息内容生成逻辑
4. `EntrustedNoticeManager` 是否存在触发入口

以上任一缺失都应在 checklist 中作为风险或待办项标出。与 DML 直接相关的枚举映射，参见 [control-desk-enum-table-mapping.md](control-desk-enum-table-mapping.md)。
