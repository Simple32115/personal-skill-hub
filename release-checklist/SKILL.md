---
name: release-checklist
author: Fathu Hu
version: 1.1.0
description: >
  基于当前分支代码变更生成后端服务的发布 checklist / release notes，适用于上线前梳理
 业务变更、数据库变更、配置变更、运维动作、监控告警、灰度回滚与风险提示。用于用户提到发布 checklist、
 上线清单、发版清单、release checklist、release notes、上线检查、发布检查等场景。

---

# Release Checklist Generator

生成一份可落盘、可补充的发布 checklist。主 skill 只保留通用后端发布检查流程；仓库或项目专属规则放到 `references/` 中按需加载。

## 使用顺序

1. 读取 [checklist-template.md](references/checklist-template.md) 作为输出骨架，并读取 [release-readiness.md](references/release-readiness.md) 作为上线就绪检查补充。
2. 先识别仓库是否命中已知项目 profile，再做后续分析：
   - 如果仓库路径、模块名、目录结构已经足以判断项目类型，立即加载对应 reference。
   - 不要等看到完整 diff 后才补加载项目 profile。
   - 项目 profile 中的基准分支、固定章节名、必查项、输出格式优先于通用规则。
3. 确认基准分支：
   - 优先使用仓库既有发布基线。
   - 命中项目 profile 时，优先使用 profile 约定的默认基线。
   - 仓库没有显式约定时，再结合分支命名或询问用户确认。
4. 收集变更信息：
   ```bash
   git log <base-branch>..HEAD --oneline
   git diff <base-branch>..HEAD --stat
   git diff <base-branch>..HEAD --name-status
   ```
   - 命中 control-desk 仓库时，优先运行 `scripts/control-desk-script-sync.sh --base <base-branch> --repo <repo-root>` 生成脚本映射与同步状态初稿。
   - 只有当脚本输出 `待同步`、`生产缺失`、`生产独有变更` 或 `[待确认]` 时，再继续对单个脚本做 `git diff` 下钻。
5. 按 `--name-status` 的状态码和文件类型分类变更：
   - 业务代码与接口
   - 数据库相关文件与实体映射
   - 配置、脚本、模板、规则资产
   - 运维、集成、任务、缓存等非代码动作
6. 生成两层业务说明：
   - 精简版：面向产品/业务，一句话概括功能变化，不写代码细节。
   - 详细版：面向开发/测试，写明类、方法、配置、脚本、影响范围和发布动作。
   - 两层业务说明写在同一份 checklist 中，先精简版后详细版。
   - 除业务说明外，数据库变更、配置变更、运维动作、风险提示等章节只保留一份，不要在两版说明后重复。
7. 输出发布检查项：
   - 数据库变更：DDL、DML、回填、幂等性、执行顺序。
   - 配置变更：应用配置、运营后台配置、feature flag、脚本或规则资产。
   - 运维动作：模板同步、外部系统联调、定时任务、缓存、消息链路。
   - 监控与告警：关键日志、指标、告警规则、trace 或链路标识。
   - 灰度与回滚：开关、流量切换、回滚单元、数据或脚本回退策略。
   - 风险提示：兼容性、灰度、回滚、外部依赖与待人工确认项。
8. 将结果写入仓库约定目录；如仓库没有固定约定，默认写到 `doc/release-checklist/checklist-<identifier>.md`。
9. 对无法从代码直接确认的项标注 `[待确认]`，并提示用户补充。

## 通用检查清单

### 业务说明

- 按功能点聚合，不按文件罗列。
- 如果仓库存在“平台级 vs 定制级”“通用能力 vs 客户能力”“核心链路 vs 边缘链路”等层次，按仓库语义组织；不要把某个项目特有的层次写死在主 skill 中。
- 描述文件操作时，严格依据 git 状态码使用“新建 / 修改 / 删除”等措辞。

### 数据库变更

- 从 `sql/`、migration、实体类、ORM 映射、XML/DSL 中识别 DDL。
- 从 seed 数据、枚举新增、默认值变化、JSON 结构变更、历史数据修复中识别 DML。
- 如果仓库存在“枚举值新增必然伴随表数据插入”的规则，把映射关系写入项目 reference，而不是直接写入主 skill。

### 配置与部署资产

- 检查 `application*.yml`、feature flag、任务开关、模板、脚本、规则、导出配置、运营后台配置。
- 如果仓库区分测试/生产目录，比较是否存在漏同步。
- 如果配置存在环境外置 API、控制台或后台页面，只在项目 reference 中描述具体入口。
- 如果项目 profile 要求将“脚本同步”和“系统配置”拆成固定小节，必须遵循，不要退化成泛化配置表。

### 运维与风险

- 检查第三方系统、消息通知、缓存 key、定时任务、模板资源、灰度开关和回滚路径。
- 对“代码已改但仍需人工执行”的动作单列，避免淹没在业务说明里。

### 监控与告警

- 检查新增或改造的写路径、异步任务、回调入口和外部调用是否补齐日志、指标和告警。
- 如果代码已经暴露 traceId、tenantId、业务 id、taskId 等关键追踪标识，发布清单中要明确其验证方式。
- 如果无法从代码确认告警是否已配置，必须标注 `[待确认]`，不要默认“运维会补”。

### 灰度与回滚

- 检查是否存在 feature flag、租户开关、任务开关、流量切换或批次回滚单元。
- 涉及 DDL、回填、脚本同步或外部依赖切换时，要写清执行顺序和回退前提。
- 如果只能代码回滚、无法数据回滚，要显式写出不可逆影响和止损方案。

### 依赖就绪

- 检查数据库、配置中心、定时任务、消息队列、模板资源、脚本资产和外部系统权限是否已经具备上线条件。
- 对跨团队依赖统一标注负责人、确认状态和阻塞风险。

## 项目化引用

只在仓库明显匹配时加载项目 reference，不要把项目常量反向写回主 skill。

- 所有仓库：始终加载 [checklist-template.md](references/checklist-template.md) 和 [release-readiness.md](references/release-readiness.md)。
- control-desk 仓库：当仓库路径或模块名已经出现 `cube-control-desk`、`cube-control-desk-biz`、`scripts-prod`、`control-desk-admin` 等特征时，立即加载：
  - [control-desk-release-profile.md](references/control-desk-release-profile.md)
  - [control-desk-tenant-and-scripts.md](references/control-desk-tenant-and-scripts.md)
  - [control-desk-enum-table-mapping.md](references/control-desk-enum-table-mapping.md)
  - 优先使用 `scripts/control-desk-script-sync.sh` 产出“脚本配置修改”部分的表格和详细同步说明。

## 交互策略

- 首次生成后，告知用户文件路径，并询问是否有遗漏的业务变更或运维动作。
- 用户补充后，直接增量更新已有 checklist，而不是整份重写。
- 对无法从代码确认的内容，使用 `[待确认]` 标注，并尽量附带推断依据。
- 如果发现测试/生产配置或脚本漏同步，需要显著提醒。
- 如果代码已暴露出配置线索，先记录“为什么怀疑要改配置”，再向用户确认具体配置范围与值。

## 维护原则

- 主 `SKILL.md` 只放通用流程、输出要求和加载策略。
- 仓库特有的分支名、模块命名、租户映射、后台 API、通知链路规则，全部写入 `references/`。
- 如果后续支持其他项目，为该项目新增独立 profile 文件，不要继续堆叠在 control-desk reference 中。
- 当同类检查反复依赖固定命令或解析逻辑时，优先补充 `scripts/`，而不是把长命令和解析细节塞进文档。
