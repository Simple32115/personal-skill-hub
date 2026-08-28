# 上手流程

本文说明 Personal Skill Hub 的整体用法：从安装到日常维护。

## 1. 准备

- 克隆或拉取本仓库到本机固定路径，例如 `D:\workSpace\personal-skill-hub`
- 确认已安装 Python（部分 init 脚本需要）和 Git
- 在 Windows 上优先使用 `sync-skills-link.ps1` 或 `sync-skills-link.cmd`

## 2. 选择使用模式

### 模式 A：单项目直接使用

适合只在一个仓库里写代码。

1. 进入本仓库根目录
2. 执行同步：

```powershell
.\sync-skills-link.ps1 -Ai cursor -Project D:\workSpace\<your-project> -Force
```

3. 在 Cursor 里描述任务，Agent 会自动匹配已安装的 Skill

### 模式 B：跨应用协调仓

适合前后端分离、多仓库协同。

1. 用 `cross-app-fullstack-init-dev` 创建协调仓
2. 在协调仓的 `local-env.yaml` 里配置各应用本地路径
3. 同步协调 Skill：

```powershell
.\sync-skills-link.ps1 -Ai codex -Project D:\workSpace\<coordination-repo> -Force
```

4. 按应用分别同步对应 Skill 到各子项目
5. 用 `cross-app-fullstack-dev` 做需求分析、方案、Contract Review 和任务编排
6. 具体编码交给 `backend-*`、`frontend-*` 等应用 Skill

路由细节见 [skill-routing-overview.md](skill-routing-overview.md)。

## 3. 日常维护循环

```text
遇到问题或规范缺口
    ↓
修改 personal-skill-hub 里对应 Skill
    ↓
git commit && git push
    ↓
重新 sync 到正在使用的项目（-Force 覆盖旧版本）
    ↓
在新任务里验证 Agent 是否按新规则执行
```

## 4. Skill 结构怎么读

每个 Skill 目录通常包含：

| 文件 | 作用 |
| --- | --- |
| `SKILL.md` | 主入口：何时用、必须遵守的底线、references 索引 |
| `references/` | 详细 playbook、模板、检查清单 |
| `scripts/` | 脚手架生成、扫描等可执行脚本 |

Agent 应优先读 `SKILL.md`，再按需读 references，而不是一次性加载全部文件。

## 5. 协调仓 skill-install

`skill-install/` 用于在协调仓里规划「给哪个应用装哪个 Skill」：

1. 基于 `local-env.yaml` 输出安装计划
2. 获得确认后再执行安装
3. 当前 `install-skills.py` 为安全占位，不会自动覆盖 Skill

## 6. 常见问题

**Q：同步后 Cursor 里看不到 Skill？**

- 确认目标路径：项目级为 `<project>\.cursor\skills`
- 重新打开项目或重启 Cursor
- 用 `-DryRun` 检查脚本实际会写到哪里

**Q：改了 Skill 但 Agent 还是旧行为？**

- 对目标项目重新执行 `-Force` 同步
- 确认改的是 personal-skill-hub 主库，不是项目里 stale 的副本

**Q：跨应用任务该用哪个 Skill？**

- 编排与门禁：`cross-app-fullstack-dev`
- PRD 写作：`prd-gen-cross-app-fullstack`
- 具体应用实现：见 [skill-routing-overview.md](skill-routing-overview.md)
