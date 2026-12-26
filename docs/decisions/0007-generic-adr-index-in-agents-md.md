# 0007: 用 AGENTS.md 内嵌索引取代 opencode.json

- 日期：2026-12-26
- 状态：accepted

## Context

ADR 0006 通过 `templates/opencode/opencode.json` 的 `instructions` 把 `docs/decisions/INDEX.md` 注入每轮上下文，并据此声称「常驻召回」。实际只有 OpenCode 读 `opencode.json`：Codex、Cursor、Copilot、Claude Code 都不会读它，只能靠 `AGENTS.md` 的「先看 INDEX」软约束，索引对多数工具并不常驻。同时模板目录名 `templates/opencode/` 也暗示整套规范绑定 OpenCode，与「Skill 产出对 OpenCode / Codex / Claude Code 通用」的目标不一致。

约束不变：零运行时依赖（只用 Python 标准库）、不装 CLI、不接外部记忆服务、不引入任何工具专属配置文件。

## Decision

- **删除 `templates/project/opencode.json`**；模板目录 `templates/opencode/` 更名为 `templates/project/`。
- `adr_index.py` 不再生成 `docs/decisions/INDEX.md`，改为把索引写回项目根 `AGENTS.md` 中 `<!-- ADR-INDEX:START -->` 与 `<!-- ADR-INDEX:END -->` 之间的区块：
  - 每条 ADR 一行：`- [编号](docs/decisions/文件) · 日期 · 状态 · 标题 — Decision 首句（≤120 字）`；被取代的显示 `superseded → NNNN`。
  - 区块整体原子替换；`AGENTS.md` 缺失或标记不唯一/缺失时报错退出 1，不猜测位置写入。
  - `--check` 比较 `AGENTS.md` 当前内容与重新渲染后的内容，不一致（过期或被手改）即退出 1；`search` 不变。
- `AGENTS.md` 是唯一注入通道：OpenCode / Codex / Cursor / Copilot 等直接读取；Claude Code 在 `CLAUDE.md` 写一行 `@AGENTS.md` 即可读到同一份内容，无需额外配置。
- 模板 `AGENTS.md` 预置空的索引区块，复制到新项目后 `python scripts/adr_index.py --check` 立即为 0（0 条 ADR）。

## Consequences

- 索引对所有读取 `AGENTS.md` 的工具生效，不再有「OpenCode 能召回、其他工具靠自觉」的偏差；目标项目少一个配置文件。
- 索引随 `AGENTS.md` 进入上下文，每增加一条 ADR 约多一行（≤120 字摘要）。小项目几十条 ADR 仍可控；若将来超过约 50 条，可把摘要截断长度调小或只在索引保留标题，属局部改动。
- `AGENTS.md` 被脚本改写，需要纳入版本管理并在 ADR 变更后重跑 `adr_index.py`；`--check` 负责发现过期。
- 历史 ADR 0002–0006 中出现的 `templates/opencode/` 路径是当时事实，不改写；以本 ADR 为准。

## Verification

- 临时项目（仅复制 `templates/project/` 的 `AGENTS.md`、`docs/`、`scripts/`）：初始 `--check` 退出 0（0 entries），不生成 `INDEX.md`。
- 新增带 frontmatter 的 ADR 后运行脚本：`AGENTS.md` 区块出现一行带链接、日期、状态、标题与摘要；`--check` 退出 0；`search <关键词>` 命中。
- 改 ADR 标题不重跑：`--check` 退出 1；手改区块：`--check` 退出 1；重跑后恢复 0。
- 坏 ADR（缺 frontmatter / 非法 status）：脚本退出 1 且 `AGENTS.md` 不变；删除标记或整个 `AGENTS.md`：退出 1。
- 反向用例：`superseded` + `superseded_by` 渲染为 `superseded → NNNN`。
- 仓库侧：`grep -rn "opencode.json" templates/ README.md` 仅剩「不需要 opencode.json」的说明；`python scripts/sync_skills.py --check` 仍全 OK。
