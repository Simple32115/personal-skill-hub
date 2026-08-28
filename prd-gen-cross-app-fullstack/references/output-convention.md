# PRD 落盘约定

## 默认目录

| 目录 | 作用 |
| --- | --- |
| `prd-drafts/` | 产品 PRD 创作过程目录，未确认前都放这里 |
| `prd-drafts/<version-or-topic>/requirements/` | 多主需求版本的主需求子目录 |
| `prd-drafts/<version-or-topic>/requirements/<nn-topic>/PRD.md` | 某个主需求的独立 PRD 明细 |
| `prd-drafts/<version-or-topic>/assets/` | 图片、原型、附件和结构化说明 |
| `prd/<version>/` | 产品确认完成后的正式 PRD 目录 |

## 过程目录结构

```text
prd-drafts/
  <version-or-topic>/
    00-context.md
    01-discovery.md
    interaction-log.md
    open-questions.md
    change-log.md
    02-prd-draft.md
    03-prd-review.md
    image-requirements.md
    requirements/
      README.md
      01-<main-requirement>/
        PRD.md
      02-<main-requirement>/
        PRD.md
    assets/
```

`requirements/` 仅在版本包含多个主需求或主题域时创建；如果版本只有一个主需求，可直接在 `02-prd-draft.md` 写完整需求明细。

## 正式目录结构

```text
prd/
  <version>/
    PRD.md
    prd-review.md
    change-summary.md
    open-questions-closed.md
    image-requirements.md
    requirements/
      README.md
      01-<main-requirement>/
        PRD.md
    assets/
```

## 命名规则

- `version` 优先使用产品确认的版本号，例如 `v1.2.0`、`p0/v0.1.0`、`REQ-2026-001`。
- 没有版本号时，过程目录可用短主题，例如 `merchant-opening-flow`。
- 正式发布前必须补齐版本号。
- 主需求子目录使用两位序号 + 英文短主题，例如 `01-file-management`、`02-billing-management`；共享文档中使用相对路径引用。
- 共享文档不得写本机绝对路径。

## 多主需求拆分规则

| 场景 | 处理 |
| --- | --- |
| 同一版本只有一个清晰主需求 | 可直接在 `02-prd-draft.md` 写完整需求明细 |
| 同一版本包含多个主需求、业务域或能力域 | 根目录 `02-prd-draft.md` 作为版本总览，创建 `requirements/<nn-topic>/PRD.md` 存放主需求明细 |
| 产品后续新增独立主需求 | 新增下一个编号子目录，不把新主题追加到已有主需求文档中 |
| 开放问题跨多个主需求 | 保留在根目录 `open-questions.md`，并在相关子 PRD 中列出本组问题摘要 |
| 正式发布 | 保留同样的 `requirements/` 结构复制到 `prd/<version>/` |

## 发布前检查

| 检查项 | 要求 |
| --- | --- |
| PRD 状态 | 产品已确认完成 |
| 阻塞疑问 | 无 |
| 版本号 | 已确认 |
| 需求 ID | 稳定 |
| 主需求目录 | 多主需求版本已按 `requirements/<nn-topic>/` 拆分 |
| 交互记录 | 已覆盖所有产品输入轮次 |
| 变更记录 | 所有增删改有原因、影响范围和确认状态 |
| 附件 | 相对路径可访问 |
| Review | 已通过或仅剩非阻塞项 |
