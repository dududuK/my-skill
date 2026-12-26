# 0004: 剔除 poteto-mode 的 Cursor 专属载荷

- 日期：2026-12-26
- 状态：accepted

## Context

0003 已把 `poteto-mode` 降级为「可选参考手册」，但 41 个文件全部留在仓库里。逐项复核「哪些是真的用不了」后确认三档：

- **确实用不了**：`SKILL.md` 第 33 行要求「用到某条 principle 就必须读它的 leaf skill」，但被点名的 12 个 `principle-*` 以及 `architect`、`arena`、`figure-it-out`、`technical-writing`、`no-comments`、`deslop`、`poteto-agent` 都未同步；playbooks 里还有 12 处 Cursor 专属内容（`/setup-pstack`、`cursor-team-kit`、`~/.cursor/rules/pstack`、`~/.cursor/projects/`、`claude-opus-5-5-*`、`@cursor-skill`）。
- **纯死重**：`scripts/` 的 16 个文件全属 `@cursor-skill/poteto-mode-tools`（bun + commander 的 `watch-pr` PR 看板 CLI 与 `worktree-audit.sh`，`bootstrap.ts` 还会跑 `bun install`），只被 5 个 playbook 引用；`references/bugbot-triage.md` 是 Cursor Bugbot 评论分类手册，只被 `babysit.md` 与这些脚本引用。
- **仍有价值**：`SKILL.md` 方法论正文、`worker.md`、17 个平台无关的 playbook（feature / bug-fix / investigation / refactoring / prototype / perf-issue 等）可作参考手册；`unslop` 单文件自包含，可显式清理文本。

## Decision

在 `manifest.json` 的 `poteto-mode.exclude` 中剔除：

```json
["scripts", "references/bugbot-triage.md",
 "playbooks/babysit.md", "playbooks/eval.md", "playbooks/session-pickup.md",
 "playbooks/shipping.md", "playbooks/worktree-cleanup.md"]
```

保留 `poteto-mode`（19 文件：`SKILL.md`、`worker.md`、17 个 playbook）与 `unslop`（1 文件），并继续维持「可选、需显式 `@poteto-mode` / `@unslop`、不是流程阶段」的定位。

## Consequences

- `skills/poteto-mode` 由 41 文件收敛为 19 文件；全仓库 58 → 36 文件，7 个条目不变。
- 不再引入 bun / commander 等运行时要求；阶段 3 仍由 `tdd` + `diagnosing-bugs` + `## 验证命令` 硬闸门驱动。
- 残留 dangling 引用：`SKILL.md` 仍指向已剔除的 Babysit / Shipping playbook，`playbooks/autopilot-full.md` 仍引用 `playbooks/shipping.md` 与 `playbooks/babysit.md`，`playbooks/opening-a-pr.md` 提到 babysit；这些是上游原文，同步生成物不手改，由 `AGENTS.md` 声明「已剔除、不要引用」兜底。
- 若将来要恢复完整 poteto-mode 编排能力，需同时同步 `principle-*` leaf 与兄弟 skill，并在清单层处理 `disable-model-invocation`，成本另评。

## Verification

- `python scripts/sync_skills.py --skill poteto-mode`：`poteto-mode: updated`、`unslop: unchanged`、`changed=1 total=2`，退出码 0。
- `python scripts/sync_skills.py`：`changed=0 total=7`，退出码 0；`--check` 退出码 0。
- 7 个条目 `lock`（`files`、`tree_sha256`、`entrypoint_sha256`）与本地 36 个文件逐一校验一致；`skills/poteto-mode` 含 `SKILL.md`、`worker.md` 与 17 个 playbook，无 `scripts/`、无 `references/`。
- `skills/poteto-mode` 内对已剔除项（`scripts/`、`watch-pr`、`bugbot`、`babysit.md` 等）的引用仅剩上述文档性提及，无文件缺失导致的代码路径断链。
