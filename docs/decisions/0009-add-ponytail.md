# 0009: 加入 ponytail 及其命令 Skills

- 日期：2026-12-29
- 状态：accepted

## Context

用户要求把 `DietrichGebert/ponytail` 项目也纳入本仓库的 Skill 单点同步体系。核查上游 `main` 后确认：

- 核心提示词是 `skills/ponytail/SKILL.md`（懒惰资深开发：最小改动解决问题，级别 lite / full / ultra）。
- 同一 `skills/` 目录下还有 6 个配套命令 Skill：`ponytail-review`、`ponytail-audit`、`ponytail-debt`、`ponytail-gain`、`ponytail-help`、`ponytail-task-to-pr`，均为标准 `SKILL.md` 目录结构。其中 `ponytail-help` 只是命令速查卡，内容重复 `ponytail/SKILL.md` 与 README，且含 Claude Code 插件专属说明，不纳入。
- 仓库其余目录（`.claude-plugin`、`commands`、`hooks` 等）是各 agent 平台的安装适配层，不进入本仓库的同步范围。
- `ponytail-task-to-pr` 带 `disable-model-invocation: true`，只应在用户显式调用时运行（会推送 GitHub、创建/评论 PR）。

## Decision

- `manifest.json` 新增 6 条 `role: "primary"` 条目，来源统一为 `DietrichGebert/ponytail@main`，`entrypoint.mode: "upstream"`：
  - `ponytail` → `skills/ponytail`
  - `ponytail-review` → `skills/ponytail-review`
  - `ponytail-audit` → `skills/ponytail-audit`
  - `ponytail-debt` → `skills/ponytail-debt`
  - `ponytail-gain` → `skills/ponytail-gain`
  - `ponytail-task-to-pr` → `skills/ponytail-task-to-pr`
- 不纳入 `ponytail-help`（速查卡重复且含平台专属说明），不整库镜像；6 个 Skill 互相独立，不设 `dependencies`。
- 运行 `python scripts/sync_skills.py` 写入 lock 并刷新 `SYNC_REPORT.md`；README 的 Skill 表、文件树、条目数量（8 → 14）与验收项同步更新。
- 模板 `AGENTS.md` 同步修改：阶段 3 施工说明与分工约定加入可选的 `ponytail` 最小完整改动与 `shortcut:` 约定，列出只读命令（review / audit / debt / gain），并明确 `ponytail-task-to-pr` 仅显式调用；阶段 5 增加可选只读审查说明。五阶段闸门顺序不变，ponytail 不设为强制阶段。

## Consequences

- 清单从 8 条增至 14 条；新增 6 个本地 Skill 目录，每日自动同步覆盖上游更新。
- `ponytail` 及其只读命令（review / audit / debt / gain）可独立调用；`ponytail-task-to-pr` 因上游 `disable-model-invocation: true` 不会自动触发。
- 不引入上游的 hooks / 平台插件文件，保持本仓库「仅标准 SKILL.md」的跨 agent 约定。
- 上游若新增或重命名命令 Skill，需要重新扫描 `skills/` 并补录 manifest（见 Verification）。

## Verification

- `python scripts/sync_skills.py` 输出 6 个新 Skill 为 `added`，其余 `unchanged`；再次运行输出 `changed=0 total=14`。
- `skills/ponytail/SKILL.md` 及 5 个 `skills/ponytail-*/SKILL.md` 均存在且非空，HTTP 拉取时逐 blob 校验 git SHA-1 通过；`skills/ponytail-help/` 不存在。
- `manifest.json` 新条目均写入 40 位 `commit_sha` 与 `entrypoint_sha256`、`tree_sha256`；`SYNC_REPORT.md` 列出 14 条。
- README 中 `SKILL.md` 数量、Skill 表、文件树、Workflow 条目数与验收项已全部改为 14 条。
- `templates/project/AGENTS.md` 已加入 ponytail 说明，且不再出现未纳入的 `ponytail-help`；五阶段闸门与 `adr_index.py --check` 仍通过。
