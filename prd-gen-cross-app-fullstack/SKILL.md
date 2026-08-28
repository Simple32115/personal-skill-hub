---
name: prd-gen-cross-app-fullstack
description: 面向产品人员在 AI 全栈协调仓内通过多轮交互创作、澄清、调整、评审和定稿 AI 易理解 PRD 的工作流 skill。用于产品根据想法、业务描述、历史 PRD、development/fixes/tests 文档、截图或原型图持续完善跨应用全栈版本 PRD；支持随时新增、删除、调整需求，并对不理解、不合理、冲突或风险点及时提问和给建议；需要在 PRD 未完成时沉淀到过程目录，确认完成后再发布到正式版本 PRD 目录；需要与 `$cross-app-fullstack-dev` 配合，把定稿 PRD 交给开发流程做需求拆解、方案、测试、编码和验收时使用。
---

# PRD Gen Cross App Fullstack

## Overview

在协调仓内帮助产品人员把零散想法、图片、原型和系统现状，通过多轮交互逐步整理成“AI 易理解、开发可落地”的 PRD。PRD 未确认前只写入过程目录；产品确认完成后，才复制到正式 `prd/<version>/`，作为 `$cross-app-fullstack-dev` 的开发输入。

这个 skill 只负责 PRD 创作、澄清、变更追踪、评审和定稿，不替代开发方案设计、Contract Review、编码、测试或 E2E。正式开发交给 `$cross-app-fullstack-dev`。

## Read References

| File | 作用 | 何时读取 |
| --- | --- | --- |
| [references/workflow.md](references/workflow.md) | PRD 创作阶段、门禁、与开发流程交接 | 始终读取 |
| [references/interactive-collaboration.md](references/interactive-collaboration.md) | 多轮交互、需求增删改、疑问建议和变更闭环规则 | 每次产品继续补充或调整需求时读取 |
| [references/output-convention.md](references/output-convention.md) | 过程目录、正式目录、命名和发布规则 | 创建或移动 PRD 文档时读取 |
| [references/prd-quality.md](references/prd-quality.md) | AI 易理解 PRD 的内容质量标准 | 起草、评审、定稿时读取 |
| [references/templates/prd-draft.md](references/templates/prd-draft.md) | PRD 主文档模板 | 创建 PRD 草稿时读取 |
| [references/templates/main-requirement-prd.md](references/templates/main-requirement-prd.md) | 多主需求版本的主需求子 PRD 模板 | 版本包含多个主需求、业务域或能力域时读取 |
| [references/templates/interaction-log.md](references/templates/interaction-log.md) | 产品多轮交互记录模板 | 建立过程目录或每次交互时读取 |
| [references/templates/change-log.md](references/templates/change-log.md) | PRD 需求变更记录模板 | 产品增删改需求时读取 |
| [references/templates/open-questions.md](references/templates/open-questions.md) | 疑问、建议和阻塞问题跟踪模板 | 发现不理解、不合理或冲突点时读取 |
| [references/templates/image-requirement.md](references/templates/image-requirement.md) | 图片/原型驱动需求模板 | 用户上传截图或原型图时读取 |
| [references/templates/prd-review.md](references/templates/prd-review.md) | PRD 评审与定稿检查模板 | 产品确认前读取 |

## Workflow

1. 读取协调仓上下文。
   - 先读根目录 `README.md`，确认应用清单、目录约定、默认 skill 和版本目录。
   - 优先读取已有 `prd/`、`development/`、`fixes/`、`tests/`、`docs/` 中与当前主题相关的文档，理解系统现状、历史决策、已知缺陷和测试口径。
   - 没有必要时不要扫描业务代码；只有 PRD 必须依赖真实实现细节且文档不足时，才建议用户转开发 skill 或明确授权再看代码。
2. 建立 PRD 过程目录。
   - 默认使用 `prd-drafts/<version-or-topic>/`。
   - 在产品未确认前，所有草稿、图片说明、交互记录、变更记录、开放问题、评审意见都留在过程目录。
   - 初始化 `interaction-log.md`、`change-log.md`、`open-questions.md`、`01-discovery.md`、`02-prd-draft.md` 和 `03-prd-review.md`。
   - 当一个版本包含多个主需求或主题域时，在过程目录下建立 `requirements/<nn-topic>/PRD.md` 子目录；根目录 `02-prd-draft.md` 只做版本总览、需求索引、全局开放问题和交接信息，不把所有需求明细堆在一个文件里。
   - 不直接写入正式 `prd/<version>/`。
3. 按轮次收集输入和问题。
   - 支持用户直接描述需求、粘贴业务规则、上传图片/原型、引用历史 PRD 或测试缺陷。
   - 把每次产品输入归类为：新增需求、调整需求、删除需求、补充说明、澄清答复、图片/原型输入、定稿确认。
   - 每轮都更新 `interaction-log.md`；涉及需求内容变化时同步更新 `change-log.md` 和 PRD 草稿。
4. 澄清、建议和变更闭环。
   - 对不清楚的背景、目标、角色、流程、边界、验收口径和关联需求提出问题。
   - 对明显不合理、前后冲突、范围过大、验收不可测、与历史文档不一致的内容，及时指出并给出建议方案。
   - 所有阻塞疑问写入 `open-questions.md`；阻塞疑问未关闭前，PRD 状态只能是“草稿 / 待确认”。
   - 产品新增、删除或调整需求时，必须说明影响到的需求 ID、角色、流程、数据、验收和开发交接点；删除需求也要保留删除原因。
5. 生成和维护 PRD 草稿。
   - 使用 `templates/prd-draft.md`。
   - 必须包含版本号、版本主题、版本背景、版本目标、需求列表、逻辑图、用例图、需求明细、非目标、约束、验收标准和开发交接信息。
   - 需求明细必须包含需求描述、约束、职责、要达到的目标、关联需求、依赖、异常、权限、数据、埋点/日志、验收口径。
   - 当需求列表明显分属多个主需求时，按主需求拆分为 `REQ-GROUP-xx`，并使用 `templates/main-requirement-prd.md` 为每个主需求生成独立 `requirements/<nn-topic>/PRD.md`；根 PRD 保留总览和索引，子 PRD 承载该主需求的详细逻辑图、需求列表、需求明细和本组开放问题。
   - 每轮变更后维护需求状态：草稿、待澄清、已确认、已删除、延期。
6. 处理图片需求。
   - 用户上传图片、截图、流程图或原型时，先用 `templates/image-requirement.md` 把图片转成结构化需求说明。
   - 图片只作为输入证据，不把“看起来像”当事实；不确定的控件、字段、状态和流程必须提问。
7. 评审和定稿。
   - 使用 `templates/prd-review.md` 检查完整性、一致性、可测试性、跨应用影响和开发可落地性。
   - 检查 `interaction-log.md`、`change-log.md`、`open-questions.md` 与 PRD 主文档是否一致。
   - 产品未明确确认前，不能把过程 PRD 发布到正式 `prd/<version>/`。
8. 发布正式 PRD。
   - 产品确认完成后，将过程目录中的最终 PRD 复制到 `prd/<version>/`。
   - 同步复制必要的图片说明、附件索引、变更摘要、开放问题关闭结论和 PRD review 结论。
   - 在最终 PRD 中写明“交接给 `$cross-app-fullstack-dev` 的开发输入”。

## Coordination With `$cross-app-fullstack-dev`

- `prd-gen-cross-app-fullstack` 产出正式 PRD 后，`$cross-app-fullstack-dev` 从 `prd/<version>/` 读取它，进入开发侧 00 阶段。
- 正式 PRD 应尽量提供稳定需求 ID，方便开发侧生成 `01-requirements-details.md`、`04-test-cases.md` 和多任务拆分。
- 如果 PRD 已明显大到需要多任务开发，应在 PRD 中给出“建议任务拆分线索”，但最终拆任务由 `$cross-app-fullstack-dev` 在 02 阶段确认。
- 不要在 PRD 阶段指定代码实现细节到类/方法级，除非来自已确认的系统约束；PRD 应明确业务目标、交互规则、数据口径、边界和验收。

## Core Rules

- 过程稿和正式稿必须分离：未确认写 `prd-drafts/`，确认后复制到 `prd/<version>/`。
- 共享 PRD 不写本机绝对路径；图片、原型、附件使用协调仓相对路径。
- 生成 PRD 前优先参考协调仓已有文档，不默认扫描系统代码。
- PRD 要让 AI 和开发人员都能直接落地：需求 ID 稳定、规则明确、边界清楚、验收可测试、关联需求可追踪。
- 对不理解、不确定、有冲突的内容先提问，不要自行脑补成确定需求。
- 产品多轮交互时，每轮输入都要留下交互记录；需求增删改都要留下变更记录。
- 不要静默删除或覆盖需求；删除、合并、延期都要保留原因、影响范围和产品确认状态。
- AI 发现需求不合理、不可测、范围过大、与历史文档冲突或影响其他需求时，必须及时提出疑问或建议，而不是被动生成文档。
- 阻塞疑问必须全部关闭后才能进入“已确认”状态；非阻塞假设必须在 PRD 中显式标注。
- 用户上传图片时，先结构化图片内容，再反问不明确点，最后合入 PRD。
- 定稿前必须做 PRD Review；存在阻塞问题时不能发布正式 PRD。

## Do Not

- 不要把未确认 PRD 写进正式 `prd/<version>/`。
- 不要把 PRD 创作过程混到 `development/`、`tests/` 或 `fixes/` 里。
- 不要在没有事实依据时编造系统现状、字段、接口、权限或数据来源。
- 不要把开发方案、接口设计、SQL、任务拆解当作产品 PRD 的替代物。
- 不要用产品确认“可以先这样写”来跳过未关闭的关键疑问；要把假设和待确认项留在 PRD 中。
- 不要只改最终 PRD 而不更新交互记录、变更记录和开放问题。
