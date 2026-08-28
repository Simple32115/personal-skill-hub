# 供应商配置管理后端设计方案

<!-- 
  这是一个简单 CRUD 需求的设计示例。
  展示轻量场景下设计文档应该精简到什么程度。
  只保留：表结构、模型、API、关键校验、验证方案。
-->

## 需求背景

运营平台需要维护供应商基础信息（名称、编码、联系方式、业务范围、状态），支持增删改查和按条件搜索。

## 设计原则

- **[REUSE]** 复用现有租户体系和审计字段自动注入
- **[NEW]** 新增 `channel_supplier` 表及对应 CRUD 接口
- **不做** 供应商与订单的关联查询，后续迭代处理

---

## 数据库表设计

#### [NEW] channel_supplier

```sql
CREATE TABLE `channel_supplier` (
    `id` BIGINT NOT NULL AUTO_INCREMENT,
    `tenant_id` INT NOT NULL COMMENT '租户ID',
    `supplier_code` VARCHAR(32) NOT NULL COMMENT '供应商编码（系统生成）',
    `supplier_name` VARCHAR(128) NOT NULL COMMENT '供应商名称',
    `contact_name` VARCHAR(64) DEFAULT NULL COMMENT '联系人',
    `contact_phone` VARCHAR(32) DEFAULT NULL COMMENT '联系电话',
    `business_scope` VARCHAR(32) DEFAULT NULL COMMENT '业务范围: FCL/LCL',
    `status` TINYINT NOT NULL DEFAULT 1 COMMENT '1=启用, 0=禁用',
    `remark` VARCHAR(512) DEFAULT NULL,
    `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `create_user` VARCHAR(64) DEFAULT NULL,
    `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    `update_user` VARCHAR(64) DEFAULT NULL,
    PRIMARY KEY (`id`),
    UNIQUE INDEX `uk_tenant_code` (`tenant_id`, `supplier_code`),
    INDEX `idx_tenant_name` (`tenant_id`, `supplier_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='供应商基础信息';
```

- `uk_tenant_code`：同租户下供应商编码唯一
- `idx_tenant_name`：按名称模糊搜索

## Model 层

#### [NEW] ChannelSupplierDTO（新增/编辑入参）

```java
@Data
public class ChannelSupplierDTO {
    private Long id;                          // 编辑时传
    @NotBlank private String supplierName;
    private String contactName;
    private String contactPhone;
    private String businessScope;             // FCL / LCL
    private Integer status;
    private String remark;
}
```

#### [NEW] ChannelSupplierQueryDTO（列表查询入参）

```java
@Data
public class ChannelSupplierQueryDTO {
    private String supplierName;              // 模糊搜索
    private String businessScope;
    private Integer status;
}
```

#### [NEW] ChannelSupplierVO（输出）

```java
@Data
public class ChannelSupplierVO {
    private Long id;
    private String supplierCode;
    private String supplierName;
    private String contactName;
    private String contactPhone;
    private String businessScope;
    private Integer status;
    private String remark;
    private Date createTime;
    private Date updateTime;
}
```

## Controller 层

#### [NEW] ChannelSupplierController

| 业务动作 | API | 方法 |
|---|---|---|
| 分页列表 | `POST /api/v1/supplier/page` | page(PageInfo<ChannelSupplierQueryDTO>) |
| 详情 | `GET /api/v1/supplier/{id}` | getById(id) |
| 新增 | `POST /api/v1/supplier` | save(ChannelSupplierDTO) |
| 编辑 | `PUT /api/v1/supplier` | update(ChannelSupplierDTO) |
| 删除 | `DELETE /api/v1/supplier/{id}` | delete(id) |

## 契约与兼容性说明

- 新增和编辑分开建模，不用一个大 DTO 同时承载“创建 + 修改 + 查询”全部语义
- 列表、详情、保存、删除的业务动作一一对应，不引入当前范围外的批量接口
- `supplierCode` 由后端生成，不开放给前端写入，避免契约和唯一索引失控
- 当前版本不涉及旧接口替换，因此兼容性主要是租户隔离和字段约束收紧，不涉及历史迁移

## 关键校验

- 新增时 `supplierCode` 系统自增生成，不接受前端传入
- 同租户下 `supplierName` 不能重复（新增和编辑时均校验）
- `businessScope` 如果传值，必须在 `BusinessScope` 枚举范围内
- 删除前检查是否有关联业务数据（当前版本可跳过，后续迭代补充）

## 验证方案

**验证层级：**
- `L2 模块/API 验证`：CRUD 主路径和数据库副作用

1. 新增供应商 → 验证 supplierCode 自动生成、租户自动注入
2. 重复名称新增 → 验证校验拦截
3. 编辑 → 验证仅指定字段更新
4. 分页查询，按名称模糊 + 状态筛选
5. 删除 → 验证数据移除

## 发布CheckList

1. 执行 `channel_supplier` 建表 SQL
2. 确认唯一索引和名称查询索引已建立
3. 确认列表、新增、编辑、删除接口已纳入回归入口
