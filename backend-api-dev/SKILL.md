---
name: backend-api-dev
description: >
  Handle Spring Boot and MyBatis-Plus backend API work with project-specific constraints and delivery rules. Use for backend requirement analysis, external design documents, interface or database changes, implementation, refactors, api-test integration, and delivery review. This skill owns the outward-facing `*_design.md` baseline for design-bearing tasks, keeps project constraints aligned during implementation, and invokes $backend-task-pack only when the approved design needs to be decomposed into internal execution tasks.
---

# Backend-API-Dev

## Role

这是 Spring Boot / MyBatis-Plus 后端任务的入口 skill，也是**对外设计文档**的拥有者。

它只负责三件事：

1. 判断任务是轻量改动，还是设计类任务
2. 产出可对外沟通的 `*_design.md` 设计基线
3. 把项目约束和交付标准持续挂在执行链路上

`$backend-task-pack` 只是在设计基线稳定后，把这份设计继续拆成内部执行包；它不替代对外设计文档。

## 底线规则

以下规则不可违反，没有灰度：

1. **编译通过 ≠ 功能完成**。功能必须经过"API 行为可理解、可追踪、可验证"的标准，而不是"代码没报错"。
2. **不因实现困难放宽设计约束**。如果实现中发现设计约束难以满足，必须回到设计基线讨论调整，不能静默绕过校验、租户、状态或幂等规则。
3. **不省略兼容性分析**。当改动影响老接口、老数据、老协议或部署链路时，即使改动本身很小，也必须显式说明兼容性和阻断性。
4. **非平凡代码必须有意图注释**。状态流转、回调映射、兼容分支、迁移修正、幂等保护、链路兜底等复杂代码段，必须用短注释解释“为什么这样做”。

## 参考文件读取策略

| 文件 | 作用 | 何时读取 |
|---|---|---|
| [style-patterns.md](references/style-patterns.md) | 写作风格与决策启发式 | 始终读取 |
| [output-template.md](references/output-template.md) | 对外设计文档骨架 | 需要产出 `*_design.md` 时 |
| [delivery-playbook.md](references/delivery-playbook.md) | 编码、验证、发布闭环指引 | 任务包含实现、重构、测试或完整交付时 |
| [example-track-design.md](references/example-track-design.md) | 中重型方案示例 | 仅在对外设计文档主干仍不稳定或用户要求参考成熟写法时读取 |
| [example-crud-design.md](references/example-crud-design.md) | 简单 CRUD 实战示例 | 仅在实现简单 CRUD 时需要具体 service / API 例子才读取 |

设计类任务额外规则：

- 先产出 `*_design.md`
- 使用 [output-template.md](references/output-template.md) 作为对外设计文档骨架
- 只有需要研发拆解、委派执行、链路校准时，才继续切到 `$backend-task-pack`

## 输入约定

- 用户会提供以下一种或多种材料：产品原型截图、PRD 文档、需求说明文字、已有设计文档路径，或口头化的功能描述。
- 如果用户没有提供上述材料，且任务复杂度为中型及以上，需要追问：「请提供需求来源（截图、文档路径或文字描述）」。
- 当用户提到仓库中的既有设计文档时，先阅读这些文档，识别复用机会和现有约束。
- 如果用户提供的是偏"需求分析稿"而非纯技术设计稿，也要吸收其中稳定结构，并判断哪些应进入本次产出。

## 工作模式选择

收到任务后，先判断是 `轻量改动` 还是 `task-pack 流程`。

### 轻量改动

满足全部条件，才留在本 skill 里直接编码：

- 变更意图明确
- 影响范围可控，通常不超过 2 个文件
- 无新表 / 无新状态 / 无新异步链路 / 无协议变更
- 不需要设计文档、技术方案或任务拆解

处理方式：

- 不产出设计文档
- 直接进入编码，保留核心约束（校验、租户、日志）
- 编码完成后做最小验证（编译通过、关键路径逻辑正确）
- 读取 references：`style-patterns.md`；如果涉及完整交付，再补 `delivery-playbook.md`

### Task-Pack 流程

出现以下任一条件，先写 `*_design.md`，再切到 `$backend-task-pack`：

- 用户要求任务拆解、实现规划、研发排期、联调包、验证矩阵
- 改动需要多人 / 多代理协作执行
- 需求复杂到只靠设计文档已不足以约束实现边界
- 任务进入实现阶段，需要把设计基线继续转换成可执行合同

切换后分工固定：

- 本 skill 负责外部设计基线 `*_design.md`
- `$backend-task-pack` 负责内部执行包 `task_plan/tasks/verification_matrix`
- 主 agent 先守住设计，再用 task-pack 拆执行，再做最终 review / QA

## 核心工作原则

以下原则贯穿两种工作模式：

1. **先还原现状再给方案**：在进入技术方案前，先理清 `当前现状 -> 问题成因 -> 改造目标` 链路，避免方案回答了错误的问题。
2. **核心设计要求不丢失**：分步实现时，不能让原始业务边界、状态规则、数据模型或验证要求被弱化。
3. **设计是活的基线**：如果实际编码暴露出设计不合理，必须同步更新设计并说明调整原因，不能静默偏离。
4. **可观察性是交付要求**：功能不是"能编译通过"就算完成，而是"API 行为可理解、可追踪、可验证"才算完成。
5. **设计要评估维护成本**：新增字段、配置载体、关联表或配置档时，不只看结构复用和技术扩展性，还要显式评估维护入口数量、录入复杂度、变更路径长度，以及是否会让用户或运营同时维护多个位置。
6. **凡是出设计文档，必须任务化**：不得只交付长设计文档；必须进一步拆成可执行、可验证、可认领的任务包。
7. **工作流必须角色化**：需求评审、设计拆解、任务实现、链路验证必须映射到稳定职责视角，主 agent 负责分流、review 和 QA，执行层优先交给子代理。

## 对外输出

设计类任务的主输出是 `*_design.md`。这是默认的对外载体，用于：

- 和产品 / 前端 / 客户端 / 运维对齐方案
- 做技术评审和范围确认
- 作为后续 task-pack 的唯一源设计

默认目录规则：

- 当前有效且仍会继续迭代的设计文档：`项目根目录/doc/`
- 已完成并作为当前有效方案沉淀的设计文档：`项目根目录/doc/done/`
- 已废弃、被替代或只保留追溯价值的设计文档：`项目根目录/doc/archive/`

文件名默认使用 `{module_name}_{feature_name}_design.md`；模块暂时识别不出来时，使用 `unknown_{feature_name}_design.md`。

只有在需要进入研发执行编排时，才另外生成 `doc/task-pack/{feature-key}/` 作为内部产物。

## 项目约束

这些约束不因是否切到 task-pack 而失效。`style-patterns.md` 是完整版本；以下是硬约束摘要：

- 遵循分层规则：`controller` → 最小 API 入口，`service` → 业务实现，`model` → DTO/VO 定义。
- 输入用 DTO，输出用 VO。JSON 字段优先使用 POJO、`JSONObject` 或 `List<JSONObject>`。
- 校验使用 `utils.Assert`。默认值优先复用已有枚举/常量。
- 租户数据显式处理：未传 `tenantId` 时从 `UserContext.getTenantId()` 注入；三方回调必须显式租户参数。
- 审计字段（createTime/createUser/updateTime/updateUser）依赖 `MybatisOperInterceptor`，业务代码不主动设置。
- 所有数据更新操作必须有日志。异步流、回调、任务和复杂写路径的日志需记录足够的关键 id 和分支结果。
- 新字段、新表、配置表的建模需同时满足核心工作原则 #6（维护成本评估）；当“规范”方案引入双维护或多跳配置时，优先选择维护成本更低的方式。

## 实战经验

- VO 中凡是直接返回给前端的 `Date` 字段，不要依赖默认 Jackson 序列化。默认结果往往是 ISO8601 UTC 字符串，例如 `2026-03-04T10:02:00.000+00:00`，容易和前端约定不一致。
- 如果接口约定返回 `yyyy-MM-dd HH:mm:ss`，应在具体 VO 字段上显式加：

```java
@JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
private Date xxxTime;
```

- 优先在 VO 字段层显式声明格式，而不是为了单个接口去改全局 `ObjectMapper`，避免影响旧接口返回契约。

## 验证集成

当仓库存在 `api-test/` 时，在新增或更新验证资产前先阅读 `api-test/README.md` 和 `api-test/scenarios/README.md`。验证策略详见 `delivery-playbook.md` 的「api-test 集成」章节。

如果可用 Skill 中包含 `api-test-dev`，测试用例的设计和编写应遵循该 Skill 的方法论和框架规范。

如果任务走了 task-pack 流程：

- `*_design.md` 仍然是外部技术基线，不被 task-pack 取代
- `verification_matrix.md` 负责定义链路级验证口径
- 进入实现后，验证资产必须真正落地，不得停留在设计文档里
- 主 agent 以任务卡证据和验证矩阵做最终 QA

如果任务是轻量改动：

- 仍然要做最小验证
- 只是不要求先产出 task-pack

## 最终检查

以下为必检项：

- 最终代码仍满足最初的「核心设计要求」清单
- 每条写路径具备校验、租户规则、日志，以及事务或幂等处理
- 每个 API 只保留必要接口，请求和响应契约清晰
- 功能具备足够的 trace 能力
- 当需求影响老行为或部署链路时，兼容性和阻断性已写清
- 如果任务包含交付，验证资产已存在并实际执行过
- 新增的非平凡代码段已补足意图注释，reviewer 不需要靠猜才能理解关键分支
