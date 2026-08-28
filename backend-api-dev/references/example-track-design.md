# 提单详情页埋点功能（PHT 统计）实现方案

<!-- 
  这是一个中重型需求的设计示例。
  展示的是完整设计文档的结构和深度，而非业务细节。
  实际使用时根据需求裁剪章节。
-->

## 需求背景

在 cube-bill-mgmt 运营平台中，实现提单详情页埋点功能，跟踪操作员的有效作业耗时（PHT）。

**核心概念:**
- **Session**: 打开详情页生成唯一 session_id，绑定标签页生命周期
- **事件类型**: enter / exit / active_change / heartbeat（4 种）
- **PHT**: 仅累加同一 session 内 `active_status=true` 且 `current_status` 在限定范围内的片段时长

<!-- 注释：需求背景要说明"为什么要做"，而不是重复 PRD -->

---

## 整体架构

<!-- 注释：用 Mermaid 展示核心数据流和计算链路 -->

```mermaid
graph TD
    A["前端"] -->|"上报事件"| B["TrackingEventController"]
    B --> C["TrackingEventService"]
    C -->|"写入 calc_status=0"| D["bl_tracking_event"]

    E["PhtCalcJob (xxl-job)\n每2分钟"] -->|"1.扫描待计算session"| D
    E -->|"2.增量结算session"| F["BLPhtSessionSummaryService"]
    F -->|"写入/更新"| G["bl_pht_session_summary"]
    E -->|"3.按mbl聚合"| H["BLPhtSummaryService"]
    H -->|"聚合写入"| I["bl_pht_account_summary"]
    H -->|"聚合写入"| J["bl_pht_order_summary"]

    K["看板 Controller"] -->|"stats/detail"| J
```

<!-- 注释：对有时序要求的逻辑补 sequence diagram -->

```mermaid
sequenceDiagram
    participant FE as 前端
    participant BE as 后端

    FE->>BE: enter (T0, active=true)
    Note right of BE: session 开始, PHT=0
    FE->>BE: active_change (T1, active=false)
    Note right of BE: 片段 T0~T1: active + 状态在范围 → duration += (T1-T0)
    FE->>BE: active_change (T3, active=true)
    Note right of BE: T1~T3: inactive → 不计入
    FE->>BE: exit (T5, active=true)
    Note right of BE: T3~T5: active → duration += (T5-T3)
```

---

## 详细设计

### 1. 数据库表设计

<!-- 注释：每张表说明职责、关键字段、索引及原因 -->

#### [NEW] bl_tracking_event（埋点事件明细表）

```sql
CREATE TABLE `bl_tracking_event` (
    `id` BIGINT NOT NULL AUTO_INCREMENT,
    `cid` INT NOT NULL COMMENT '租户ID',
    `mbl_id` BIGINT NOT NULL COMMENT '提单委托ID',
    `session_id` VARCHAR(64) NOT NULL COMMENT '会话ID',
    `event_type` VARCHAR(32) NOT NULL COMMENT 'enter/exit/active_change/heartbeat',
    `event_time` BIGINT NOT NULL COMMENT '事件时间戳 (ms)',
    `active_status` TINYINT(1) NOT NULL COMMENT '当前活跃状态',
    `calc_status` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '0=待统计, 1=已统计',
    -- 省略其余字段...
    PRIMARY KEY (`id`),
    INDEX `idx_pending_session` (`calc_status`, `cid`, `mbl_id`, `session_id`, `id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

**索引说明：**
- `idx_pending_session`：服务待计算 session 扫描查询，避免全表扫描

<!-- 注释：索引要写原因，不只写索引名 -->

#### [NEW] bl_pht_session_summary / bl_pht_account_summary / bl_pht_order_summary

<!-- 注释：三层汇总表形成计算链路 session → account → order，看板直查 order 层 -->

**三层汇总关系：**
```
session_summary.session_duration  → 单 session 有效片段累加
account_summary.total_pht         = SUM(session_summary.session_duration) WHERE mbl_id + account_id
order_summary.total_pht           = SUM(account_summary.total_pht) WHERE mbl_id
```

### 2. Model 层

<!-- 注释：列出 entity、DTO、VO、enum，只展示关键字段 -->

#### [NEW] TrackingEventDTO

```java
@Data
public class TrackingEventDTO {
    @NotNull  private Long mblId;
    @NotBlank private String sessionId;
    @NotBlank private String eventType;
    @NotNull  private Long eventTime;        // ms
    @NotNull  private Boolean activeStatus;
    private Integer currentStatus;
    private String exitReason;               // 仅 exit
}
```

#### [NEW] 看板 VO（PhtSummaryStatsVO / PhtDetailVO / AccountPhtVO）

<!-- 注释：VO 设计要绑定具体 UI 区域 -->

### 3. Service 层

<!-- 注释：列核心方法、输入输出、校验、副作用 -->

#### [NEW] BLTrackingEventService

- `reportEvent(TrackingEventDTO)` — 校验 + 保存（accountId 从登录态注入，cid/blNo 从 mblId 关联查询注入）
- `getPendingSessionCalcList()` — 查 `calc_status=0`，返回 session 维度快照
- `markAsCalculated(sessionId, maxEventId)` — 快照点标记，避免误标新事件

#### [NEW] PhtCalcJob — 定时计算

<!-- 注释：关键逻辑用伪代码固定 -->

```
1. 取快照：扫描 calc_status=0 的 session + maxEventId
2. 逐 session 增量计算 → 更新 session_summary
3. 按 mblId 聚合 → 更新 account_summary + order_summary
4. 仅对"session 成功 + mbl 聚合成功"的 session 标记 calc_status=1
```

**竞态安全：** 计算期间新上报事件 `id > maxEventId`，不会被标记为已统计，下一轮扫描会再次触发。

### 4. Controller 层

<!-- 注释：以 UI 区域为中心，不发明用不到的接口 -->

| UI 区域 | API | 请求 | 响应 |
|---|---|---|---|
| 事件上报 | `POST /api/v1/bl/tracking/report` | TrackingEventDTO | void |
| 汇总指标 | `POST /api/v1/bl/pht/stats` | PhtDashboardQueryDTO | PhtSummaryStatsVO |
| 明细列表 | `POST /api/v1/bl/pht/detail` | PageInfo | PhtDetailVO |

### 5. 契约与运行保障结论

<!-- 注释：中重型需求要体现契约和运行保障不是实现后再补 -->

- `report` 接口只接收事件上报动作必需字段，不暴露内部汇总结构
- 业务拒绝和系统异常语义分离；非法事件类型、缺失 session、非法状态组合都应是明确拒绝，而不是模糊失败
- 事件排序使用 `(event_time, id)`，并通过 `maxEventId` 快照避免 job 标记误伤新事件
- 日志和指标至少覆盖 `tenantId`、`mblId`、`sessionId`、`accountId`、`traceId`
- 发布前必须确认 job 开关、日志检索条件、异常告警和回滚方式

### 5. 实现约束

<!-- 注释：硬规则集中收口，防止实现时被二次发挥 -->

- Session 是最小计算单元，不跨 session 累计
- 排序使用 `(event_time, id)`，避免同毫秒乱序
- 单次相邻事件跨度超过 5 分钟时，不累计该片段
- `is_completed` 判定使用完成态状态集合

---

## 验证方案

<!-- 注释：中重型需求至少体现 L2 和上线前的发布验证 -->

**验证层级：**
- `L2 模块/API 验证`：事件上报、session 汇总、看板查询
- `L3 端到端验证`：前端上报事件后经 job 聚合到看板的主路径

1. 模拟完整事件序列 → 验证 session_summary.session_duration
2. 连续两轮 job → 验证增量计算不重复消费
3. 调用 stats/detail API → 验证看板数据
4. 重复触发 job → 验证 `last_calc_time` 幂等

## 发布CheckList

1. 执行建表 SQL，并确认 job 发布顺序晚于表结构变更
2. 确认 job 开关、调度频率和回滚方式
3. 确认关键日志、错误告警和 session 聚合异常检索条件
4. 确认前端事件上报字段与后端契约一致
