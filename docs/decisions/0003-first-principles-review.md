# 0003: 第一性原理复核闭环缺口

- 日期：2026-12-26
- 状态：accepted

## Context

按「小白用 AI 交付一个能跑、能证明、能改的项目」反推最小能力，复核现有 7 个 Skill 后发现：

- `tdd` 缺 `tests.md`、`mocking.md`，`architecture-decision-records` 缺 `references/*`：此前在 GitHub API 限流下手工列文件，漏了同一 commit 的兄弟文件。
- AGENTS.md 只说「跑真实命令验证」，没规定验证命令写在哪、怎么复核，「测试全绿」可能只是 AI 自述。
- 测试变红、运行报错时没有可用的排错流程。
- OpenCode 文档确认 `disable-model-invocation: true` 生效（等同 `autoinvoke: false`），`poteto-mode`、`poteto-help`、`unslop` 默认对模型不可见。
- `poteto-mode` 引用的 25 个 `principle-*` 及 `architect`、`arena`、`figure-it-out`、`technical-writing`、`no-comments`、`/deslop` 等均未同步；其 `/setup-pstack`、`cursor-team-kit`、模型 slug、`poteto-agent` 属 Cursor 专属。`poteto-help` 36 个引用全部指向不存在的文件，对小白无价值。

## Decision

- **验证命令硬闸门**：AGENTS.md 新增「验证命令」一节，要求项目维护 `## 验证命令`；规格模板新增同名段落；阶段 3 与交付前自检必须原样执行该命令并贴出最后一次输出。
- **新增 `diagnosing-bugs`**：`mattpocock/skills` 的 `skills/engineering/diagnosing-bugs`，排除 `agents/openai.yaml`，补阶段 3 的失败回路口与根因定位。
- **移除 `poteto-help`**：从 `manifest.json` 与 `skills/` 删除，并同步清理 `poteto-mode` 的 `dependencies`。
- **降级 `poteto-mode`**：不再作为阶段 3 编排器，只保留为可选参考手册；AGENTS.md 写明其 `disable-model-invocation: true` 语义、需 `@poteto-mode` 显式加载、未同步的 `principle-*` 与兄弟 skill 不得虚构。
- **`unslop` 改为显式可选**：仅在用户 `@unslop` 时使用，不再声称回复自动遵循。
- 阶段 3 主流程改由 `tdd` + `diagnosing-bugs` + AGENTS.md 闸门驱动。

## Consequences

- 7 个条目仍为单点同步、零额外运行时依赖；`skills/` 由 59 个文件变为 58 个（删 `poteto-help` 3 个，加 `diagnosing-bugs` 2 个）。
- 阶段 3 不依赖任何 Cursor 专属机制；`poteto-mode` 的 playbooks 仍可读，但不再被流程强制。
- 若后续想恢复 `poteto-mode` 的编排能力，需要按 `manifest.json` 追加 `principle-*` leaf 与兄弟 skill，并在 OpenCode 中移除 `disable-model-invocation` 的约束（不能手改生成物，需在清单层做变换）。

## Verification

- `python scripts/sync_skills.py` 退出码 0，`diagnosing-bugs: added`，其余 6 项 `unchanged`。
- `python scripts/sync_skills.py --dry-run --skill poteto-mode` 仅解析出 `poteto-mode` 与 `unslop`（不再引用已删除的 `poteto-help`）。
- 每个条目 `lock` 的 `files`、`tree_sha256`、`entrypoint_sha256` 与本地文件逐一校验一致；`skills/tdd` 含 `tests.md`/`mocking.md`，`skills/architecture-decision-records` 含 `references/`。
- `templates/opencode/AGENTS.md` 含「验证命令」一节与更新后的阶段 3；`docs/specs/README.md` 模板含 `## 验证命令`。
