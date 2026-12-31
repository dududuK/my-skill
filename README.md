# AI Coding Skills 单点同步仓库

## 3 步用到新项目（小白入口）

**部署只认一个文件夹：`deploy/`。** 要复制到业务项目的东西全在里面；`deploy/` 之外（`manifest.json`、`scripts/sync_skills.py`、`docs/decisions/`、`.github/` 等）都是维护者文件，**不要复制**。

```bash
# 1. 复制 deploy/ 的内容到目标项目（在业务项目根目录执行）
mkdir -p .opencode/skills
cp -r <本仓库>/deploy/skills/. .opencode/skills/
cp -r <本仓库>/deploy/AGENTS.md <本仓库>/deploy/docs <本仓库>/deploy/scripts ./
#    skills 目录按你用的 agent 调整：OpenCode 用 .opencode/skills/，Claude Code 用 .claude/skills/
#    不需要 opencode.json 或任何工具专属配置：五阶段规范与 ADR 索引都在 AGENTS.md 里

# 2. 在该项目里用任意编码 agent 打开（OpenCode / Codex / Claude Code / Cursor …），按 AGENTS.md 的五阶段闸门推进
#    Claude Code 在项目根 CLAUDE.md 写一行 @AGENTS.md 即可读到同一份规范
#    阶段 1 grilling → 阶段 2 写 docs/changes/<name>/（delta + proposal + tasks）
#    → 阶段 3 tdd + diagnosing-bugs → 阶段 4 architecture-decision-records
#    → 阶段 5 code-refactoring；收尾用 python scripts/spec_archive.py archive <name> 归档
#    unslop 仅作可选文本清理，需显式 @unslop 加载

# 3. 验证安装是否到位
ls .opencode/skills/*/SKILL.md    # 应看到 14 个 SKILL.md
python scripts/spec_archive.py check
python scripts/adr_index.py --check   # 应输出 ADR index OK (0 entries)；之后每次新增 ADR 重跑 adr_index.py
```

Windows PowerShell 见下方「本地初始化」。**只有维护上游清单时才需要运行 `scripts/sync_skills.py`。**

仅从四个上游仓库**单点拉取指定 Skill 子目录**，不整库镜像、不做全量软链。每日自动同步，产出标准 `SKILL.md` 目录结构（可直接放入 OpenCode 的 `.opencode/skills/`，同样适配 Codex / Claude Code 等）。

| Skill | 上游 | 实测上游子路径 | 本地输出 |
| --- | --- | --- | --- |
| `grilling` | `mattpocock/skills@main` | `skills/productivity/grilling` | `deploy/skills/grilling/SKILL.md` |
| `tdd` | `mattpocock/skills@main` | `skills/engineering/tdd` | `deploy/skills/tdd/SKILL.md`（依赖 `codebase-design`、`code-review`） |
| `codebase-design`（`tdd` 依赖） | `mattpocock/skills@main` | `skills/engineering/codebase-design` | `deploy/skills/codebase-design/SKILL.md` + `DEEPENING.md` + `DESIGN-IT-TWICE.md`（接口形状存疑时的深模块词汇） |
| `code-review`（`tdd` 依赖） | `mattpocock/skills@main` | `skills/engineering/code-review` | `deploy/skills/code-review/SKILL.md`（Standards + Spec 双轴审查） |
| `unslop`（可选文本清理） | `cursor/plugins@main` | `pstack/skills/unslop` | `deploy/skills/unslop/SKILL.md`（自包含，`disable-model-invocation: true`，需 `@unslop` 显式加载） |
| `diagnosing-bugs` | `mattpocock/skills@main` | `skills/engineering/diagnosing-bugs` | `deploy/skills/diagnosing-bugs/SKILL.md` |
| `architecture-decision-records` | `wshobson/agents@main` | `plugins/documentation-generation/skills/architecture-decision-records` | `deploy/skills/architecture-decision-records/SKILL.md` |
| `code-refactoring` | `wshobson/agents@main` | `plugins/code-refactoring` | `deploy/skills/code-refactoring/SKILL.md`（由 `commands/refactor-clean.md` 确定性适配）+ 完整上游插件文件 |
| `ponytail` | `DietrichGebert/ponytail@main` | `skills/ponytail` | `deploy/skills/ponytail/SKILL.md`（懒惰资深开发：最小改动解决问题；lite / full / ultra） |
| `ponytail-review` | `DietrichGebert/ponytail@main` | `skills/ponytail-review` | `deploy/skills/ponytail-review/SKILL.md`（改动审查：正确 / 安全 / 负载 / 测试 / 性能 / 精简） |
| `ponytail-audit` | `DietrichGebert/ponytail@main` | `skills/ponytail-audit` | `deploy/skills/ponytail-audit/SKILL.md`（全仓审查，按优先级排序，只读报告） |
| `ponytail-debt` | `DietrichGebert/ponytail@main` | `skills/ponytail-debt` | `deploy/skills/ponytail-debt/SKILL.md`（收集 `shortcut:` 注释为债务台账） |
| `ponytail-gain` | `DietrichGebert/ponytail@main` | `skills/ponytail-gain` | `deploy/skills/ponytail-gain/SKILL.md`（展示基准测试量化收益） |
| `ponytail-task-to-pr` | `DietrichGebert/ponytail@main` | `skills/ponytail-task-to-pr` | `deploy/skills/ponytail-task-to-pr/SKILL.md`（任务到 PR + 多轮审查；`disable-model-invocation: true`，仅显式调用） |

`ponytail-help` 未纳入：它只是命令速查卡，内容重复 `ponytail/SKILL.md` 与 README，且含 Claude Code 插件专属说明。

记忆层不接入付费 Hindsight，也不在仓库中引入外部记忆服务；决策统一使用项目本地 `docs/decisions/`（ADR），并由 `scripts/adr_index.py` 把索引直接嵌进项目根 `AGENTS.md`（所有读取 `AGENTS.md` 的工具都可见，不需要 `opencode.json` 或任何工具专属配置；详见「本地规格与决策工具」一节），规范见 [`deploy/AGENTS.md`](deploy/AGENTS.md)。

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
│   ├── 0004-poteto-mode-trim.md            # 剔除 poteto-mode 的 Cursor 专属载荷
│   ├── 0005-remove-poteto-mode.md          # 移除 poteto-mode，消除结构性断链
│   ├── 0006-local-spec-lifecycle-and-adr-index.md  # 补齐规格增量归档与 ADR 常驻索引
│   ├── 0007-generic-adr-index-in-agents-md.md      # 删除 opencode.json，ADR 索引内嵌 AGENTS.md
│   ├── 0008-add-codebase-design-and-code-review.md # 补齐 tdd 引用的 codebase-design / code-review
│   ├── 0009-add-ponytail.md                 # 加入 ponytail 及其命令 Skills
│   └── 0010-deploy-folder.md                # 部署内容收拢到 deploy/ 单文件夹
├── scripts/sync_skills.py                  # 单文件、仅 Python 标准库（维护者用，不复制）
└── deploy/                                 # ★ 部署文件夹：要复制到目标项目的全部内容，只认它
    ├── AGENTS.md                           # 五阶段闸门 + 本地 ADR 规范 + 内嵌 ADR 索引区块
    ├── docs/
    │   ├── specs/README.md                  # 阶段 2 规格格式与流转说明（spec.md 由脚本维护）
    │   ├── changes/README.md                # 阶段 2 变更提案模板（proposal / delta / tasks）
    │   └── decisions/README.md              # 阶段 4 ADR 模板（含 frontmatter）与索引说明
    ├── scripts/
    │   ├── spec_archive.py                  # 规格 delta 校验 / 合并 / 归档（标准库）
    │   └── adr_index.py                     # 刷新 AGENTS.md 内嵌 ADR 索引、--check 与关键词检索（标准库）
    └── skills/                             # 同步生成物（只读，勿手改）
        ├── grilling/
        ├── tdd/
        ├── codebase-design/                 # tdd 依赖：深模块词汇（SKILL + 2 篇参考）
        ├── code-review/                     # tdd 依赖：Standards + Spec 双轴审查
        ├── diagnosing-bugs/
        ├── unslop/                          # 可选文本清理（需 @unslop 显式加载）
        ├── architecture-decision-records/
        ├── code-refactoring/
        ├── ponytail/                        # 懒惰资深开发：最小改动（lite / full / ultra）
        ├── ponytail-review/                 # 改动审查（只读）
        ├── ponytail-audit/                  # 全仓审查（只读）
        ├── ponytail-debt/                   # shortcut: 债务台账
        ├── ponytail-gain/                   # 基准收益展示
        └── ponytail-task-to-pr/             # 任务到 PR（需显式调用）
```

## manifest.json 字段

- `repo` / `ref`：上游仓库与分支（也可填 tag 或 commit SHA 以固定版本）。
- `upstream_path`：仅拉取该子目录；脚本按 `git tree` 过滤并校验每个 blob 的 git SHA-1。
- `local_path`：本地输出目录，必须位于仓库根内；约定统一为 `deploy/skills/<id>`，使同步生成物直接落在部署文件夹里。
- `entrypoint.mode`：`upstream`（上游必须存在 `source`，即 `SKILL.md`）或 `adapt-command`（上游命令文件缺失即报错，存在则确定性生成 `SKILL.md`）。
- `dependencies` / `dependency_of`：声明强依赖关系；`--skill <id>` 自动连带同步依赖。
- `exclude`：可选，按文件精确路径或目录前缀剔除不适用内容（上游平台元数据，如 `.claude-plugin`、`agents/openai.yaml`、`commands`）；`SKILL.md` 不可被剔除，`adapt-command` 的源仍会被读取用于生成 `SKILL.md` 后再剔除。
- `lock`：同步后写入 `commit_sha`、`synced_at`、`files`、`entrypoint_sha256`、`tree_sha256`。

脚本只写 `manifest.json` 的 `lock`、`deploy/skills/` 下声明的目标目录以及 `SYNC_REPORT.md`。所有上游内容先在内存中完成下载与校验，任何 404 / 缺 `SKILL.md` / 校验失败都会非零退出且不触碰现有文件。

## 本地初始化

```bash
# 1. 初始化仓库（如尚未初始化）
git init
git add .
git commit -m "chore: init skill sync repo"

# 2. 首次同步（会填充 manifest.json 的 lock 并生成 SYNC_REPORT.md）
python scripts/sync_skills.py

# 3. 安装到某个项目（示例为 OpenCode）：只复制 deploy/ 的内容
mkdir -p <your-project>/.opencode/skills
cp -r deploy/skills/. <your-project>/.opencode/skills/
cp -r deploy/AGENTS.md deploy/docs deploy/scripts <your-project>/

# 4. 检查是否有上游更新 / 单 Skill 同步
python scripts/sync_skills.py --check
python scripts/sync_skills.py --skill tdd
```

Windows PowerShell 进行第 3 步可用：

```powershell
New-Item -ItemType Directory -Force -Path "<your-project>\.opencode\skills" | Out-Null
Copy-Item -Recurse -Force "deploy\skills\*" "<your-project>\.opencode\skills\"
Copy-Item -Recurse -Force "deploy\AGENTS.md", "deploy\docs", "deploy\scripts" "<your-project>\"
```

## 本地规格与决策工具（零依赖）

两个脚本装在**目标项目**的 `scripts/` 下（不随 Skill 同步），只用 Python 标准库：

| 命令 | 作用 |
| --- | --- |
| `python scripts/spec_archive.py check [--strict]` | 校验全部 `docs/specs/**/spec.md` 的 Requirement/Scenario 完整性，以及每个未归档 `docs/changes/<name>/delta.md` 是否合法；`--strict` 额外要求没有未归档 change（交付前自检用） |
| `python scripts/spec_archive.py archive <name>` | 校验 delta（`ADDED` 不重名、`MODIFIED`/`REMOVED` 必须命中现存 Requirement、每条有 GIVEN/WHEN/THEN Scenario）→ 合并进 `docs/specs/<模块>/spec.md` → 归档到 `docs/changes/archive/YYYY-MM-DD-<name>/`；任何校验失败都非零退出且不改任何文件 |
| `python scripts/adr_index.py` | 扫描 `docs/decisions/NNNN-*.md` 的 frontmatter，刷新项目根 `AGENTS.md` 中 `<!-- ADR-INDEX:START/END -->` 之间的常驻索引（编号、日期、状态、标题、一句话决策） |
| `python scripts/adr_index.py --check` | 索引过期、ADR 缺 frontmatter，或 `AGENTS.md`/标记缺失时退出码 1（交付前自检用） |
| `python scripts/adr_index.py search <关键词>` | 在所有 ADR 正文里检索，输出 `文件:行号`（无命中退出码 1） |

规格两层结构：`docs/specs/<模块>/spec.md` 是现行行为唯一事实源；每次需求在 `docs/changes/<name>/` 写 `proposal.md` + `delta.md` + `tasks.md`，验证全绿后由 `archive` 合并归档——多轮变更靠归档累积历史，不再手改 specs。详细格式见 `docs/changes/README.md`。

ADR 的「常驻召回」：索引由 `adr_index.py` 生成并直接嵌在 `AGENTS.md`（`<!-- ADR-INDEX:START -->` 与 `<!-- ADR-INDEX:END -->` 之间，勿手改），不依赖 `opencode.json` 或任何工具专属配置。OpenCode / Codex / Cursor / Copilot 等都读 `AGENTS.md`；Claude Code 在 `CLAUDE.md` 写一行 `@AGENTS.md` 即可读取同一份内容。模型先看索引、命中再打开对应 ADR 全文。

## Workflow 使用

- 定时：`schedule` 每天 UTC 00:00 运行一次（默认 `auto-commit`，有变更才提交）。
- 手动：`workflow_dispatch` 支持两个输入：
  - `skill`：单个 skill id，多个用逗号分隔；留空表示全量（当前 14 个条目；`tdd` 依赖 `codebase-design` 与 `code-review`，`--skill tdd` 会连带同步）。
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
  "local_path": "deploy/skills/my-skill",
  "entrypoint": { "mode": "upstream", "source": "SKILL.md", "target": "SKILL.md" },
  "lock": null
}
```

然后运行 `python scripts/sync_skills.py --skill my-skill`，确认 `deploy/skills/my-skill/SKILL.md` 存在后提交。

**移除**：从 `manifest.json` 删除对应条目（若有其他 skill 通过 `dependencies` 引用它，一并清理），删除 `deploy/skills/<id>/`，运行 `python scripts/sync_skills.py` 刷新报告并提交。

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

- [ ] `python scripts/sync_skills.py` 退出码为 0，十四个 skill 均输出 `added` / `updated`。
- [ ] `deploy/skills/grilling/SKILL.md`、`deploy/skills/tdd/SKILL.md`、`deploy/skills/codebase-design/SKILL.md`、`deploy/skills/code-review/SKILL.md`、`deploy/skills/diagnosing-bugs/SKILL.md`、`deploy/skills/architecture-decision-records/SKILL.md`、`deploy/skills/code-refactoring/SKILL.md` 均存在且非空；`deploy/skills/tdd/` 含 `tests.md`、`mocking.md`，`deploy/skills/codebase-design/` 含 `DEEPENING.md`、`DESIGN-IT-TWICE.md`，`deploy/skills/architecture-decision-records/` 含 `references/`；可选文本清理 `unslop` 已落盘。
- [ ] `deploy/skills/ponytail/SKILL.md`、`deploy/skills/ponytail-review/SKILL.md`、`deploy/skills/ponytail-audit/SKILL.md`、`deploy/skills/ponytail-debt/SKILL.md`、`deploy/skills/ponytail-gain/SKILL.md`、`deploy/skills/ponytail-task-to-pr/SKILL.md` 均存在且非空。
- [ ] `manifest.json` 每个条目的 `lock` 均含 40 位 `commit_sha` 与 `entrypoint_sha256`、`tree_sha256`。
- [ ] `SYNC_REPORT.md` 列出全部条目的 commit、文件数与摘要；Step Summary 在 Actions 页面可见。
- [ ] 再次运行 `python scripts/sync_skills.py` 输出 `changed=0`；`--check` 退出码为 0。
- [ ] 手动触发 `workflow_dispatch` 且 `skill=tdd` 时仅变更 `deploy/skills/tdd`、`manifest.json` 与 `SYNC_REPORT.md`。
- [ ] 人为把 `manifest.json` 中某个 `upstream_path` 改成不存在的路径后运行脚本：报错、非零退出，且 `deploy/skills/` 下所有文件与修改前一致。
- [ ] 目标项目 `.opencode/skills/` 中可见上述 `SKILL.md`，`AGENTS.md` 含五阶段闸门与 `## 验证命令` 一节，`docs/specs/README.md`、`docs/changes/README.md`、`docs/decisions/README.md` 模板均已就位。
- [ ] 目标项目 `AGENTS.md` 含 `<!-- ADR-INDEX:START -->`/`<!-- ADR-INDEX:END -->` 区块，`python scripts/adr_index.py --check` 退出码为 0；新增 ADR 后重跑脚本索引更新，故意手改区块会被 `--check` 判为过期；目标项目与 `deploy/` 中均无 `opencode.json`。
- [ ] 目标项目 `python scripts/spec_archive.py check` 退出码为 0；新建一个 change 后 `archive` 能把 delta 合并进 `docs/specs/` 并移入 `docs/changes/archive/`，删除 Scenario 的坏 delta 会让 `archive` 非零退出且 `docs/specs/` 保持不变。
