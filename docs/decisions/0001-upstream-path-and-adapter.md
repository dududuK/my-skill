# 0001: 上游路径核定与 SKILL.md 适配策略

- 日期：2026-12-26
- 状态：accepted

## Context

按同步清单核查上游仓库时，发现两处与预期不一致：

1. `cursor/plugins` 中 `poteto-mode` 的真实路径是 `pstack/skills/poteto-mode`，不存在 `plugins/pstack/skills/poteto-mode`（GitHub API 返回 404）。
2. `wshobson/agents` 中 `plugins/code-refactoring` 是 Claude Code 插件目录，只包含 `commands/`、`agents/` 与 `.claude-plugin/plugin.json`，**上游没有 `SKILL.md`**；其 `commands/refactor-clean.md` 承载了重构提示词。
3. `poteto-mode/SKILL.md` 声明兄弟 skill 位于 `../<name>/SKILL.md`，因此最小依赖需放在同级目录。

## Decision

- `manifest.json` 记录实测的上游子路径，并在 `lock` 中保存 commit SHA、文件数和 SHA-256 摘要。
- 仅纳入 `poteto-mode` 的最少强依赖 `poteto-help` 与 `unslop`；排除 `pstack-claude` 等重复适配版与 `principle-*` 全量包。
- `mattpocock/skills` 的 `grill-me` 只是 157 字节转发壳（`Call the Skill tool with "grilling"`），已移除；阶段 1 直接使用 `grilling`，避免双入口与触发摇摆。
- `code-refactoring` 使用受控适配器 `entrypoint.mode = "adapt-command"`：脚本必须确认上游 `commands/refactor-clean.md` 存在且含 `description` frontmatter，再确定性生成 `SKILL.md`；源缺失即报错阻断，不静默生成空文件。
- `manifest.json` 的 `exclude` 字段可按需剔除上游平台元数据；`code-refactoring` 保留完整上游插件文件（`exclude: []`，含 `.claude-plugin`/`agents`/`commands`）作为参考，同时生成 OpenCode 可用的 `SKILL.md`。
- 记忆层只用项目本地 `docs/decisions/` ADR，不引入 Hindsight 或外部记忆服务。

## Consequences

- 同步结果保持 OpenCode / Codex / Claude Code 通用的 `SKILL.md` 结构，单目录可独立安装。
- `code-refactoring/SKILL.md` 为生成物，禁止手工编辑；上游若原生提供 `SKILL.md`，把 `entrypoint.mode` 改为 `upstream` 并设 `source` 为 `SKILL.md` 即可。

## Verification

- `python scripts/sync_skills.py --dry-run` 同步的条目均通过 blob SHA-1 校验，且每个本地目录存在非空 `SKILL.md`（当前共 7 个）。
- `python scripts/sync_skills.py --check` 在同步后返回 0，且再次同步输出 `changed=0`。
