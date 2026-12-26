# 0008: 补齐 tdd 引用的 codebase-design 与 code-review

- 日期：2026-12-26
- 状态：accepted

## Context

用户发现 `skills/tdd/SKILL.md` 写着：接口形状存疑（模块多深、接缝在哪、接口暴露什么）时"call the Skill tool with `codebase-design`"，但 `manifest.json` 与 `skills/` 里都没有这个 Skill。核查上游 `mattpocock/skills@688f28b1fffc` 后确认：

- `codebase-design` 真实存在：`skills/engineering/codebase-design/`，含 `SKILL.md`、`DEEPENING.md`、`DESIGN-IT-TWICE.md`、`agents/openai.yaml`，前三个自包含（互相引用均在目录内）。
- 同一份 `tdd/SKILL.md` 还提到 `code-review`（"Refactoring … belongs to the review stage (see the `code-review` skill)"），该 Skill 同样缺失；上游存在 `skills/engineering/code-review/`（`SKILL.md` + `agents/openai.yaml`），`SKILL.md` 单文件自包含。
- 这与 ADR 0005 移除 `poteto-mode` 的标准一致：**不允许 Skill 文档引用本地不存在的兄弟 Skill**，否则模型按指引调用会失败或退化成猜。

## Decision

- `manifest.json` 新增两条，均为 `role: "dependency"`、`dependency_of: ["tdd"]`，来源 `mattpocock/skills@main`，`exclude: ["agents/openai.yaml"]`（与同源 Skill 一致剔除 Codex 元数据）：
  - `codebase-design` → `skills/engineering/codebase-design`（3 个文件）
  - `code-review` → `skills/engineering/code-review`（1 个文件）
- 给 `tdd` 条目补 `dependencies: ["codebase-design", "code-review"]`，使 `--skill tdd` 连带同步二者。
- 模板 `AGENTS.md`：阶段 3 增加"接口形状存疑时加载 `codebase-design` 词汇（参考字典，不是流程）"；分工约定补 `codebase-design` 与 `code-review`；阶段 5 增加可选的 `code-review` 只读双轴审查（Standards + Spec），明确它不替代瘦身、也不是闸门；阶段表同步。
- README：Skill 表新增两行并标注 `tdd` 依赖、文件树、安装验收的 Skill 数量（6 → 8）与 `changed` 说明同步更新。

## Consequences

- 清单从 6 条增至 8 条、本地 17 → 21 个 Skill 文件；`tdd` 引用的两个兄弟 Skill 都在本地可调用，闭环多了一个可选的审查入口。
- `codebase-design` 是"参考字典"型 Skill，不改变五阶段闸门的强制顺序；`code-review` 为可选，不设为交付闸门，避免流程变重。
- 已知残留：`code-review/SKILL.md` 在缺少 issue tracker 时提示运行 `/setup-matt-pocock-skills`（用户级环境设置，不在本仓库范围）；它的 Spec 轴会优先在 `docs/specs/` 找规格，与本地规格目录兼容；`GLOSSARY.md` 是各 Skill 都提到的项目级可选文件，不是缺失 Skill。
- 上游更新 `tdd` 若再引用新兄弟 Skill，需要重新扫描（见 Verification）并补录。

## Verification

- `python scripts/sync_skills.py` 输出 `codebase-design: added`、`code-review: added`、其余 `unchanged`，`changed=2 total=8`；再跑输出 `changed=0`。
- `python scripts/sync_skills.py --check` 8 条全部 OK；`skills/codebase-design/` 有 `SKILL.md`、`DEEPENING.md`、`DESIGN-IT-TWICE.md`，`skills/code-review/` 有 `SKILL.md`。
- 扫描 `skills/**/*.md` 中形如 skill 名的引用（`Skill tool with`、反引号 kebab-case）：除 npm 包/规则名（`eslint-plugin-*` 等）外，没有引用本地缺失的 Skill。
- README 中 `SKILL.md` 数量、Skill 表、文件树、验收项已全部改为 8 条；`AGENTS.md` 阶段 3/5 与分工约定已写入两个 Skill。
