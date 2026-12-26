# 0002: 小白完整流程闭环的选型取舍

- 日期：2026-12-26
- 状态：accepted

## Context

目标是让小白用这套仓库跑通「澄清 → 规格 → 开发验证 → 决策沉淀 → 行为等价瘦身」的完整闭环。
核查后阶段 2 只有 AGENTS.md 文字约定、阶段 3 缺测试闭环、阶段 4 只有 ADR 模板；

## Decision

- 新增 `mattpocock/skills` 的 `tdd`（`skills/engineering/tdd`）：补阶段 3 的红→绿→重构测试闭环，强调通过公开接口测行为、尊重 ADR，排除 Codex 专用的 `agents/openai.yaml`。
- 新增 `wshobson/agents` 的 `architecture-decision-records`：补阶段 4 的 ADR 写法辅导，与本地 `docs/decisions/README.md` 模板配套。
- 在 `templates/opencode/AGENTS.md` 阶段 5 后补「交付前自检」四项，明确「全绿才收工」。
- **暂不引入** `Fission-AI/OpenSpec` 的 Skill + CLI：它需要额外安装 Node ≥ 22.20 与全局 `openspec` CLI，对小白多一层环境门槛；改为在 `templates/opencode/docs/specs/README.md` 放一份零依赖的本地规格模板（Requirement / GIVEN-WHEN-THEN Scenario），落盘到目标项目 `docs/specs/<模块>/spec.md`，后续按需再升级为 OpenSpec CLI。
- **不引入** `mattpocock/skills` 的 `to-spec` / `implement-spec` / `code-review`：它们依赖 `/setup-matt-pocock-skills` 与外部 issue tracker，与 KISS 冲突。

## Consequences

- 7 个 Skill 全部为单点 `SKILL.md` 结构，零新增运行时依赖，复制 `.opencode/skills/` 即可用。
- 阶段 2 有明确落盘文件与模板，但仍是轻约束（人工按模板写规格），若后续需要强制变更提案与归档流程，再按 ADR 追加 OpenSpec。

## Verification

- `python scripts/sync_skills.py` 退出码为 0，7 个条目 `lock` 与本地文件 SHA-256 一致。
- `templates/opencode/AGENTS.md` 五阶段表格含 `tdd` 与 `architecture-decision-records`，并列出交付前自检清单。
