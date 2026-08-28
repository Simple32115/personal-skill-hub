# sync-skills-link 使用说明

把 Personal Skill Hub 中的一级 Skill 目录同步到不同 AI 工具的 skills 目录。

## 支持的工具

| `--ai` 值 | 项目级目标 | 全局目标 |
| --- | --- | --- |
| `cursor` | `<project>\.cursor\skills` 和 `<project>\.agents\skills` | `%USERPROFILE%\.cursor\skills` |
| `codex` | `<project>\.agents\skills` | `%USERPROFILE%\.agents\skills` |
| `claude` | `<project>\.claude\skills` | `%USERPROFILE%\.claude\skills` |
| `antigravity` | `<project>\.agents\skills`（兼容 legacy `.agent\skills`） | `%USERPROFILE%\.gemini\antigravity\skills` |

## 常用命令

### Windows（PowerShell）

```powershell
cd D:\workSpace\personal-skill-hub

# 同步到 Cursor 项目
.\sync-skills-link.ps1 -Ai cursor -Project D:\workSpace\my-app -Force

# 同步到 Codex 全局
.\sync-skills-link.ps1 -Ai codex -Global

# 只同步单个 Skill 目录（指定 source）
.\sync-skills-link.ps1 -Ai cursor -Project D:\workSpace\my-app -Source D:\workSpace\personal-skill-hub\frontend-vue-dev -Force

# 预演
.\sync-skills-link.ps1 -Ai cursor -Project D:\workSpace\my-app -DryRun

# 清理失效链接后再同步
.\sync-skills-link.ps1 -Ai cursor -Project D:\workSpace\my-app -Prune -Force
```

### macOS / Linux

```bash
./sync-skills-link.sh --ai cursor --project /path/to/project --force
./sync-skills-link.sh --ai codex --global
./sync-skills-link.sh --ai claude --project /path/to/project --dry-run
```

Windows 也可直接双击或调用 `sync-skills-link.cmd`，参数与 `.ps1` 一致。

## 参数说明

| 参数 | 含义 |
| --- | --- |
| `-Ai` / `--ai` | AI 工具：codex、claude、cursor、antigravity |
| `-Project` / `--project` | 项目根目录，脚本据此解析 skills 目标路径 |
| `-Global` / `--global` | 使用对应 AI 工具的全局 skills 目录 |
| `-Target` / `--target` | 显式指定 skills 目录，跳过 AI 路径解析 |
| `-Source` / `--source` | Skill 来源目录，默认为脚本所在目录（本仓库根） |
| `-Mode` / `--mode` | 同步模式：auto、link、copy |
| `-Force` / `--force` | 替换目标处已有同名内容 |
| `-Prune` / `--prune` | 删除目标中源里已不存在的 stale 链接 |
| `-DryRun` / `--dry-run` | 只打印将执行的操作，不实际改动 |

## 同步规则

- 只处理源目录下**直接子目录**且包含 `SKILL.md` 的项
- 默认跳过 `.system`、`.git` 等
- `link` 模式优先符号链接；Windows 权限不足时自动降级为目录 junction
- `copy` 模式把 Skill 镜像为真实文件夹（适合不支持链接的环境）

## 推荐实践

1. 日常开发：项目级同步 + `-Force` 覆盖更新
2. 多项目共用：全局同步常用 Skill（如 `cross-app-fullstack-dev`）
3. 改 Skill 后：先在本仓库 commit，再对使用的项目重新 sync
4. 不确定时：先 `-DryRun` 看目标路径是否正确
