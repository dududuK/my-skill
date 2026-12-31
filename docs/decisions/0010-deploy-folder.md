# 0010: 部署内容收拢到 deploy/ 单文件夹

- 日期：2026-12-31
- 状态：accepted

## Context

部署到新项目时，要复制的内容散在三处：根目录 `skills/`、`templates/project/AGENTS.md`、`templates/project/docs/` 与 `templates/project/scripts/`，每次都要对照 README 逐项挑，还容易漏或把维护者文件（`manifest.json`、`scripts/sync_skills.py`、本仓库的 `docs/decisions/`）误复制过去。用户要求重构目录：部署的内容全部放在一个文件夹里。

## Decision

- 新增顶层 `deploy/` 作为唯一部署文件夹，要复制到目标项目的全部内容都在里面：
  - `skills/` → `deploy/skills/`（14 个同步生成物，`git mv` 保留历史）
  - `templates/project/AGENTS.md` → `deploy/AGENTS.md`
  - `templates/project/docs/` → `deploy/docs/`
  - `templates/project/scripts/` → `deploy/scripts/`
  - `templates/` 目录删除。
- `deploy/` 之外全部是维护者文件，不复制：`manifest.json`、`scripts/sync_skills.py`、`SYNC_REPORT.md`、`docs/decisions/`、`.github/`、`.workbuddy/`。
- `manifest.json` 14 条 `local_path` 统一改为 `deploy/skills/<id>`，同步生成物直接落在部署文件夹里；`lock` 不动（内容未变，摘要仍有效）。
- `.github/workflows/sync-skills.yml` 的 `git diff` / `git add` 路径 `skills` 改为 `deploy/skills`（commit 与 pr 两个作业）。
- `deploy/scripts/adr_index.py` 错误提示中的源路径 `templates/project/AGENTS.md` 改为 `deploy/AGENTS.md`。
- README 部署入口改为「只认 `deploy/` 一个文件夹」，复制命令收敛为两条（skills 一条，`AGENTS.md` + `docs` + `scripts` 一条）；Skill 表本地输出、文件树、manifest 说明、本地初始化、PowerShell、新增/移除 Skill、验收清单同步更新。
- 历史 ADR（0001–0009）与 `.workbuddy/` 中的旧路径是当时记录，不回改；当前布局以本 ADR 与 README 为准。

## Consequences

- 部署心智模型一句话：复制 `deploy/` 的内容，其余不碰。`deploy/` 内部结构与目标项目对应关系不变（`skills/` 仍按所用 agent 放到 `.opencode/skills/` 或 `.claude/skills/`，其余三项落项目根）。
- 每日自动同步的写入目标随 `local_path` 变为 `deploy/skills/`，Workflow 提交路径已同步；同步脚本本身无硬编码 `skills/` 路径，无需改动。
- 旧文档、旧脚本里写死的 `skills/`、`templates/project/` 路径失效，需按新路径更新。

## Verification

- 临时空项目按 README 新命令部署：14 个 `SKILL.md` 就位，`AGENTS.md`、`docs/` 三个 README、`scripts/` 两个脚本齐全；`python scripts/spec_archive.py check` 退出码 0，`python scripts/adr_index.py --check` 输出 `ADR index OK (0 entries)`。
- 14 条 `local_path` 指向的目录逐一按同步脚本的 `tree_digest` 复算，文件数与 `tree_sha256` 与 `lock` 全部一致（移动未改内容）。
- `grep templates/` 在 README、`manifest.json`、Workflow、`deploy/scripts/` 无命中；README 无残留裸 `skills/` 本地路径（上游子路径列保留原样）。
- `python scripts/sync_skills.py --check` 能正常访问上游并报告既有漂移（`grilling` 上游已更新，退出码 2），与本次重构无关，未混入同步更新；下一次定时同步将写入 `deploy/skills/`。
