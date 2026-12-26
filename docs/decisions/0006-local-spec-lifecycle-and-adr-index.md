# 0006: 补齐规格增量归档与 ADR 常驻索引

- 日期：2026-12-26
- 状态：accepted
- 后续更新：常驻索引的注入方式已由 [ADR 0007](0007-generic-adr-index-in-agents-md.md) 取代——删除 `opencode.json`，索引改为内嵌 `AGENTS.md`，模板目录更名 `templates/project/`。

## Context

对照「Grill → 规格 → 开发验证 → 决策留痕 → code-refactoring」的目标链路复核后，确认两处实质差距：

1. **规格不会累积**：`docs/specs/<模块>/spec.md` 只有现行状态，每轮需求直接手改，没有 delta 提案与归档历史；多轮演进后无法回答「这次改了什么、为什么」。
2. **决策不会被想起**：ADR 存在 `docs/decisions/`，但不在每轮上下文里，模型不知道有哪些旧决策，也不会主动打开；靠人记或临时翻文件。

约束仍然成立：不装 `openspec` CLI（Node ≥ 22.20 门槛）、不接 Hindsight 或任何付费/外部记忆服务、KISS 零运行时依赖。

## Decision

**规格侧**（新增 `templates/opencode/scripts/spec_archive.py`，标准库 368 行）：

- 目录分两层：`docs/specs/<模块>/spec.md`（唯一事实源，由脚本生成）+ `docs/changes/<name>/{proposal.md,delta.md,tasks.md}`（进行中变更）+ `docs/changes/archive/YYYY-MM-DD-<name>/`（归档）。
- `delta.md` 带 frontmatter `module:` 与 `## ADDED / MODIFIED / REMOVED Requirements` 三段，沿用 Requirement / GIVEN-WHEN-THEN Scenario 写法。
- `check [--strict]`：校验 spec 与未归档 change；`--strict` 要求无未归档 change（交付前自检）。
- `archive <name>`：先全量校验（ADDED 不重名、MODIFIED/REMOVED 命中现存、Scenario 三要素齐全），通过才原子写回 spec 并移动 change 到 archive，写 `ARCHIVE.md` 记录日期与合并摘要；任何失败非零退出且不改文件。

**记忆侧**（新增 `templates/opencode/scripts/adr_index.py`，标准库 212 行）：

- ADR 强制 frontmatter：`id` / `title` / `status`（proposed|accepted|superseded|rejected）/ `date` / `tags`，可选 `superseded_by`。
- `adr_index.py` 扫描 frontmatter 生成确定性的 `docs/decisions/INDEX.md`（编号、状态、日期、标题、标签、Decision 首句摘要）；`--check` 检测索引过期或 ADR 缺 frontmatter；`search <关键词>` 提供零依赖检索。
- 模板新增 `templates/opencode/opencode.json`，通过 OpenCode 原生 `instructions: ["docs/decisions/INDEX.md"]` 把索引并入每轮上下文（OpenCode 文档确认支持本地路径/glob 合并规则且内容热加载）；`AGENTS.md` 要求先看索引、命中再读全文。

**流程落点**：`AGENTS.md` 阶段 2 改为写 `docs/changes/` 而非直改 specs；阶段 4 落盘 ADR 后重跑 `adr_index.py`；阶段 5 绿后 `archive` + `check --strict`；交付前自检扩为 5 条（含两条脚本校验命令）。

## Consequences

- 规格变更可审阅（delta）、可累积（合并进 spec）、可追溯（archive + ARCHIVE.md）。
- 决策有了常驻索引（几十行进入每轮上下文），全文按需打开；旧决策用 `superseded` 标记而非删除。
- 目标项目多出 `scripts/spec_archive.py`、`scripts/adr_index.py`、`opencode.json` 与 `docs/changes/`；仍是纯 Python 标准库，无新依赖、无网络调用。
- 局限：索引注入依赖 OpenCode 的 `instructions`（Codex / Claude Code 不读 opencode.json，靠 `AGENTS.md` 的「先看 INDEX」指令软约束）；`archive` 只处理单模块 change，跨模块要拆多个 change；没有 OpenSpec 的变更看板与交互命令。

## Verification

- 临时目标项目端到端：空项目 `check` 退出 0；新增模块 change `archive` 自动建 `docs/specs/auth/spec.md` 并归档；MODIFIED 第二轮就地替换；坏 delta（无 Scenario、MODIFIED 不存在、ADDED 重名）均退出 1 且 spec 不变；`check --strict` 在未归档时退出 1、归档后退出 0。
- `adr_index.py`：两条样例生成含 `superseded → 0003` 的 INDEX，`--check` 退出 0；`search lockout` 命中；缺 frontmatter 与 `--check` 过期均退出 1。
- 同步仓库侧：`python scripts/sync_skills.py` 仍 `changed=0 total=6`（`skills/` 未受影响）。
