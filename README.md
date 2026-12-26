# AI Coding Skills 单点同步仓库

## 3 步用到新项目（小白入口）

**本仓库是「上游同步器」，不是业务项目**；不要把整个仓库当业务代码来写。把已同步好的 Skill 与规范复制到你的业务项目即可：

```bash
# 1. 复制 Skill、AGENTS.md 与本地模板到目标项目（在业务项目根目录执行）
mkdir -p .opencode/skills docs
cp -r <本仓库>/skills/. .opencode/skills/
cp <本仓库>/templates/opencode/AGENTS.md ./AGENTS.md
cp -r <本仓库>/templates/opencode/docs/. ./docs/

# 2. 在该项目里用 OpenCode 打开，按 AGENTS.md 的五阶段闸门推进
#    阶段 1 grilling → 阶段 2 写 docs/specs/<模块>/spec.md 与验证命令 → 阶段 3 tdd + diagnosing-bugs
#    → 阶段 4 architecture-decision-records → 阶段 5 code-refactoring
#    poteto-mode / unslop 仅作可选参考，需显式 @poteto-mode / @unslop 加载

# 3. 验证安装是否到位
ls .opencode/skills/*/SKILL.md    # 应看到 7 个 SKILL.md
test -s .opencode/skills/grilling/SKILL.md && echo OK
```

Windows PowerShell 见下方「本地初始化」。**只有维护上游清单时才需要运行 `scripts/sync_skills.py`。**

仅从三个上游仓库**单点拉取指定 Skill 子目录**，不整库镜像、不做全量软链。每日自动同步，产出 OpenCode 可直接使用的 `.opencode/skills/` 兼容结构（同样适配 Codex / Claude Code 的 `SKILL.md` 约定）。

| Skill | 上游 | 实测上游子路径 | 本地输出 |
| --- | --- | --- | --- |
| `grilling` | `mattpocock/skills@main` | `skills/productivity/grilling` | `skills/grilling/SKILL.md` |
| `tdd` | `mattpocock/skills@main` | `skills/engineering/tdd` | `skills/tdd/SKILL.md` |
| `poteto-mode`（可选参考手册） | `cursor/plugins@main` | `pstack/skills/poteto-mode` | `skills/poteto-mode/SKILL.md` + `worker.md` + 17 个 playbook（19 文件；`disable-model-invocation: true`，需 `@poteto-mode` 显式加载；Cursor 专属 `scripts/` 与 5 个 PR 机器人 playbook 已 `exclude`） |
| `unslop`（可选文本清理） | `cursor/plugins@main` | `pstack/skills/unslop` | `skills/unslop/SKILL.md`（需 `@unslop` 显式加载） |
| `diagnosing-bugs` | `mattpocock/skills@main` | `skills/engineering/diagnosing-bugs` | `skills/diagnosing-bugs/SKILL.md` |
| `architecture-decision-records` | `wshobson/agents@main` | `plugins/documentation-generation/skills/architecture-decision-records` | `skills/architecture-decision-records/SKILL.md` |
| `code-refactoring` | `wshobson/agents@main` | `plugins/code-refactoring` | `skills/code-refactoring/SKILL.md`（由 `commands/refactor-clean.md` 确定性适配）+ 完整上游插件文件 |

记忆层不接入付费 Hindsight，也不在仓库中引入外部记忆服务；决策统一使用项目本地 `docs/decisions/`（ADR），规范见 [`templates/opencode/AGENTS.md`](templates/opencode/AGENTS.md)。

## 文件树

```text
.
├── .github/workflows/sync-skills.yml      # 定时 + 手动触发，最小权限，自动提交 / PR / 只读检查
├── .gitignore
├── README.md
├── SYNC_REPORT.md                          # 每次同步的 commit SHA / 文件数 / 摘要
├── manifest.json                           # 唯一清单：上游坐标 + 锁定元数据（commit SHA、SHA-256）
├── docs/decisions/
│   ├── 0001-upstream-path-and-adapter.md   # 上游路径核定与 SKILL.md 适配决策
│   ├── 0002-closed-loop-skill-selection.md # 小白闭环选型的取舍
│   ├── 0003-first-principles-review.md     # 验证命令 / 排错 / poteto 降级的取舍
│   └── 0004-poteto-mode-trim.md            # 剔除 poteto-mode 的 Cursor 专属载荷
├── scripts/sync_skills.py                  # 单文件、仅 Python 标准库
├── templates/opencode/
│   ├── AGENTS.md                           # 五阶段闸门 + 本地 ADR 规范
│   └── docs/
│       ├── specs/README.md                 # 阶段 2 规格模板（Requirement / Scenario）
│       └── decisions/README.md             # 阶段 4 ADR 模板
└── skills/                                 # 同步生成物（只读，勿手改）
    ├── grilling/
    ├── tdd/
    ├── diagnosing-bugs/
    ├── poteto-mode/                        # 可选参考手册（需 @poteto-mode 显式加载）
    ├── unslop/                             # 可选文本清理（需 @unslop 显式加载）
    ├── architecture-decision-records/
    └── code-refactoring/
```

## manifest.json 字段

- `repo` / `ref`：上游仓库与分支（也可填 tag 或 commit SHA 以固定版本）。
- `upstream_path`：仅拉取该子目录；脚本按 `git tree` 过滤并校验每个 blob 的 git SHA-1。
- `local_path`：本地输出目录，必须位于仓库根内。
- `entrypoint.mode`：`upstream`（上游必须存在 `source`，即 `SKILL.md`）或 `adapt-command`（上游命令文件缺失即报错，存在则确定性生成 `SKILL.md`）。
- `dependencies` / `dependency_of`：声明强依赖关系；`--skill <id>` 自动连带同步依赖。
- `exclude`：可选，按文件精确路径或目录前缀剔除不适用内容（上游平台元数据，或对 OpenCode 无用的 Cursor 专属载荷，如 `.claude-plugin`、`agents/openai.yaml`、`commands`、`poteto-mode` 的 `scripts` 与 PR 机器人 playbook）；`SKILL.md` 不可被剔除，`adapt-command` 的源仍会被读取用于生成 `SKILL.md` 后再剔除。
- `lock`：同步后写入 `commit_sha`、`synced_at`、`files`、`entrypoint_sha256`、`tree_sha256`。

脚本只写 `manifest.json` 的 `lock`、`skills/` 下声明的目标目录以及 `SYNC_REPORT.md`。所有上游内容先在内存中完成下载与校验，任何 404 / 缺 `SKILL.md` / 校验失败都会非零退出且不触碰现有文件。

## 本地初始化

```bash
# 1. 初始化仓库（如尚未初始化）
git init
git add .
git commit -m "chore: init skill sync repo"

# 2. 首次同步（会填充 manifest.json 的 lock 并生成 SYNC_REPORT.md）
python scripts/sync_skills.py

# 3. 安装到某个 OpenCode 项目的 .opencode/skills/
mkdir -p <your-project>/.opencode/skills
cp -r skills/. <your-project>/.opencode/skills/
cp templates/opencode/AGENTS.md <your-project>/AGENTS.md
mkdir -p <your-project>/docs
cp -r templates/opencode/docs/. <your-project>/docs/

# 4. 检查是否有上游更新 / 单 Skill 同步
python scripts/sync_skills.py --check
python scripts/sync_skills.py --skill poteto-mode
```

Windows PowerShell 进行第 3 步可用：

```powershell
New-Item -ItemType Directory -Force -Path "<your-project>\.opencode\skills", "<your-project>\docs" | Out-Null
Copy-Item -Recurse -Force "skills\*" "<your-project>\.opencode\skills\"
Copy-Item -Force "templates\opencode\AGENTS.md" "<your-project>\AGENTS.md"
Copy-Item -Recurse -Force "templates\opencode\docs\*" "<your-project>\docs\"
```

## Workflow 使用

- 定时：`schedule` 每天 UTC 00:00 运行一次（默认 `auto-commit`，有变更才提交）。
- 手动：`workflow_dispatch` 支持两个输入：
  - `skill`：单个 skill id，多个用逗号分隔；留空表示全量（如 `poteto-mode` 会自动带上 `unslop`）。
  - `mode`：`auto-commit`（默认）、`pr`（创建 PR，需在仓库 Settings → Actions 允许 Actions 创建 PR）、`check`（只读检查上游是否有新 commit，不写入）。
- 权限：顶层与 `check` 作业仅 `contents: read`；`contents: write` 仅授予 `commit` / `pr` 作业；`pull-requests: write` 仅授予 `pr` 作业。
- 密钥：不硬编码任何第三方密钥；同步上游走公开 API，Workflow 显式清空 `GITHUB_TOKEN` 以免把仓库 token 发往第三方 API。本地如遇限流，可临时设置 `GITHUB_TOKEN` 环境变量提高配额。

## 新增 / 移除单个 Skill

**新增**：在 `manifest.json` 的 `skills` 数组追加一条对象：

```json
{
  "id": "my-skill",
  "role": "primary",
  "repo": "owner/repo",
  "ref": "main",
  "upstream_path": "path/to/my-skill",
  "local_path": "skills/my-skill",
  "entrypoint": { "mode": "upstream", "source": "SKILL.md", "target": "SKILL.md" },
  "lock": null
}
```

然后运行 `python scripts/sync_skills.py --skill my-skill`，确认 `skills/my-skill/SKILL.md` 存在后提交。

**移除**：从 `manifest.json` 删除对应条目（若有其他 skill 通过 `dependencies` 引用它，一并清理），删除 `skills/<id>/`，运行 `python scripts/sync_skills.py` 刷新报告并提交。

## 排查上游目录重命名 / 断链

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| `404 Not Found: .../git/trees/...` | 仓库名或分支变化 | 在 GitHub 网页确认新仓库/分支，更新 `repo` 或 `ref` |
| `required entrypoint 'SKILL.md' not found under ...` | 上游目录被重命名、拆分或改用其他入口 | 用 GitHub API `GET /repos/{repo}/git/trees/{ref}?recursive=1` 搜索新的 `SKILL.md` 路径，更新 `upstream_path`；若上游改为命令文件，参照 `code-refactoring` 使用 `adapt-command` |
| `integrity mismatch for ...` | 网络传输损坏或上游重写历史 | 重新运行；持续失败则检查 `ref` 是否被强推 |
| `git tree truncated` | 上游仓库过大 | 不满足单点拉取前提，应换用更精确的 ref 或上游镜像，不要放宽校验 |
| `HTTP 403` / 限流 | 公开 API 每小时 60 次 | 等待配额恢复，或本地临时设置 `GITHUB_TOKEN` |
| Workflow 失败后仓库状态 | 脚本在写入前完成全部校验 | 旧版本保持不变；修复清单后重新触发 `workflow_dispatch` |

## 首次跑通验收检查项

- [ ] `python scripts/sync_skills.py` 退出码为 0，七个 skill 均输出 `added` / `updated`。
- [ ] `skills/grilling/SKILL.md`、`skills/tdd/SKILL.md`、`skills/diagnosing-bugs/SKILL.md`、`skills/architecture-decision-records/SKILL.md`、`skills/code-refactoring/SKILL.md` 均存在且非空；`skills/tdd/` 含 `tests.md`、`mocking.md`，`skills/architecture-decision-records/` 含 `references/`；可选参考 `poteto-mode`（19 文件，无 `scripts/`）与 `unslop` 已落盘。
- [ ] `manifest.json` 每个条目的 `lock` 均含 40 位 `commit_sha` 与 `entrypoint_sha256`、`tree_sha256`。
- [ ] `SYNC_REPORT.md` 列出全部条目的 commit、文件数与摘要；Step Summary 在 Actions 页面可见。
- [ ] 再次运行 `python scripts/sync_skills.py` 输出 `changed=0`；`--check` 退出码为 0。
- [ ] 手动触发 `workflow_dispatch` 且 `skill=poteto-mode` 时仅变更 `skills/poteto-mode`、`skills/unslop`、`manifest.json` 与 `SYNC_REPORT.md`。
- [ ] 人为把 `manifest.json` 中某个 `upstream_path` 改成不存在的路径后运行脚本：报错、非零退出，且 `skills/` 下所有文件与修改前一致。
- [ ] 目标项目 `.opencode/skills/` 中可见上述 `SKILL.md`，`AGENTS.md` 含五阶段闸门与 `## 验证命令` 一节，`docs/specs/README.md` 规格模板（含验证命令字段）与 `docs/decisions/README.md` ADR 模板均已就位。
