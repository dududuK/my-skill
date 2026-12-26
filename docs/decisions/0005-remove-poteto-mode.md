# 0005: 移除 poteto-mode，消除结构性断链

- 日期：2026-12-26
- 状态：accepted

## Context

0004 把 `poteto-mode` 瘦身到 19 文件（`SKILL.md` + `worker.md` + 17 个 playbook）后，仍有引用指向不存在的内容：

- `SKILL.md` 的 Principles 段要求「用到某条 principle 就读它的 leaf skill」，被点名的 12 个 `principle-*` 与 `architect`、`arena`、`figure-it-out`、`technical-writing`、`no-comments`、`deslop` 均未同步；第 27 行还路由到已剔除的 Babysit / Shipping playbook。
- 扫描 19 个保留文件，11 个仍出现 `principle-*`、`architect`、`arena`、`babysit`、`shipping`、`deslop` 等缺失名称；`playbooks/autopilot-full.md` 更是整篇基于 Cursor cloud agent 与 `cursor-team-kit`。
- `SKILL.md` 既是入口又不能被 `exclude`，因此断链无法通过再追加 `exclude` 关闭；只加说明属于「带着已知坑的说明书」，与「小白完整闭环」目标相悖。

## Decision

- 从 `manifest.json` 与 `skills/` 删除 `poteto-mode` 条目，废弃其 `dependencies: ["unslop"]` 关系。
- `unslop` 提升为独立 `primary` 条目（自包含，1 个文件，无兄弟引用），保留但仅在显式 `@unslop` 时使用。
- `templates/opencode/AGENTS.md` 删除 `poteto-mode` 段落，阶段 3 仅保留 `tdd`（测试闭环）、`diagnosing-bugs`（排障）与 `## 验证命令` 硬闸门；`unslop` 标注为可选文本清理。
- 同步更新 `README.md`（入口注释、清单表、文件树、单 Skill 示例、验收项）。

## Consequences

- 清单 7 → 6 条目：`grilling`、`unslop`、`code-refactoring`、`tdd`、`architecture-decision-records`、`diagnosing-bugs`。
- `skills/` 36 → 17 文件；剩余 6 个 Skill 全部自包含，无缺失兄弟 Skill 引用。
- 失去 17 个 playbook 参考文本（feature / bug-fix / investigation / refactoring 等）；它们本身也引用未同步的 `principle-*`，无法自洽使用。若未来需要，应先按 0003 的追加方式同步 `principle-*` leaf 再引入，而不是单独拷贝 playbook。
- 上游 `cursor/plugins` 仍通过 `unslop` 单点同步，仓库的「三个上游」范围不变。

## Verification

- `python scripts/sync_skills.py`：`changed=0 total=6`，退出码 0；`--check` 全部 OK，退出码 0；`SYNC_REPORT.md` 仅列 6 个条目。
- `find skills -type f | wc -l` = 17；各条目 `lock`（`files`、`tree_sha256`、`entrypoint_sha256`）与本地文件逐一一致。
- `grep -rn "poteto-mode\|principle-\|babysit\|shipping\.md\|watch-pr" skills/` 无命中（`architect` 的命中均为英文正文用词，非 skill 引用）。
