# AGENTS.md — OpenCode 五阶段闸门规范

本模板用于项目根目录的 `AGENTS.md`（OpenCode 会自动读取），也可复制到 Codex / Claude Code 项目作为协作约定。
所有 Skill 均为标准的 `SKILL.md` 目录结构，安装路径为项目本地 `.opencode/skills/<skill-id>/SKILL.md`。

## 记忆策略（本地优先）

**不接入付费 Hindsight，不引入任何外部记忆服务，不在仓库中部署记忆后端。**
项目决策一律以 ADR 文件沉淀在**项目本地** `docs/decisions/`：

- 文件名：`NNNN-<kebab-case-title>.md`（如 `0002-use-local-adr.md`），编号递增不复用。
- 内容：Context / Decision / Consequences / Verification 四段，写清「为什么」与「如何验证」。
- 时机：阶段 4 必须落盘；后续阶段若推翻先前决策，新增 ADR 而不是改写历史。
- 模板见 `docs/decisions/README.md`。

## 验证命令（硬闸门）

- 项目根 `AGENTS.md` 必须维护一节 `## 验证命令`，写清一条跑全部自动测试的命令（如 `pytest -q`、`npm test`），以及需要手动验证时的可复现命令。
- 阶段 2 结束时该节若为空，阶段 3 的第一步就是搭好测试运行器并补上，不得跳过。
- 任何「完成 / 全绿 / 已修复」的声明前，必须原样执行该命令，并把最后一次真实输出贴进回复；不得用「编译通过」「看起来对」代替。
- 验证命令失效（技术栈或目录变了）时，当场更新该节，不留旧命令。

## 五阶段闸门

按顺序执行，不得跳过；每一阶段只有在**退出条件**满足后才进入下一阶段。

| 阶段 | 使用 Skill / 工具 | 输入 | 退出条件（闸门） |
| --- | --- | --- | --- |
| 1. 澄清 | `grilling` | 目标、约束、模糊需求 | 设计树 frontier 为空，关键决策已由用户确认，无静默假设 |
| 2. 规格 | 本地规格模板 `docs/specs/README.md`（无 CLI） | 阶段 1 的确认结论 | `docs/specs/<模块>/spec.md` 落盘，每条 Requirement 都有 GIVEN/WHEN/THEN Scenario |
| 3. 开发验证 | `tdd`（测试闭环）+ `diagnosing-bugs`（排障）；`poteto-mode` 仅作可选参考手册 | 阶段 2 的规格与验证命令 | 最小变更实现完成；项目 `## 验证命令` 原样执行全绿并贴出真实输出 |
| 4. 决策沉淀 | `architecture-decision-records` + 本地 `docs/decisions/` | 阶段 1–3 的关键取舍 | 新增或更新 ADR，记录背景、决策、后果与验证方式 |
| 5. 行为等价瘦身 | `code-refactoring` | 阶段 3 的可运行代码与验证结果 | 删除冗余/抽象/死代码后，原有行为与验证结果完全等价 |

### 阶段 1：`grilling` 澄清

- 直接用 `grilling`：按设计树分轮提问，每轮给出推荐答案，等用户回答后重算 frontier（不经过 `grill-me` 转发壳）。
- 环境事实自己查（文件系统、工具、代码），只把**决策**交给用户；关键取舍不能靠「都行」蒙混过关。
- 禁止在 frontier 为空、用户确认达成共识前写实现代码。

### 阶段 2：本地规格（`docs/specs/`）

- 照 `docs/specs/README.md` 模板，在**目标项目**的 `docs/specs/<模块>/spec.md` 落盘，记录 what / why / scope / 不做什么 / Requirements + Scenario。
- 借用 OpenSpec 的 Requirement / Scenario 写法，不安装 `openspec` CLI，也不建 `openspec/` 目录。
- 每条 Scenario 写成 GIVEN / WHEN / THEN，供阶段 3 用 `tdd` 逐条转成测试。
- 明确「不做什么」，防止阶段 3 扩大范围。
- 在 spec 的 `## 验证命令` 写明本模块的验证方式；若项目根 `## 验证命令` 尚未建立，阶段 2 不通过。

### 阶段 3：`tdd` 开发验证（`diagnosing-bugs` 排障）

- 先声明数据形状，再写代码；跨函数边界用最小结构，不提前抽象；只做满足规格的最小改动。
- 用 `tdd` 建立测试闭环：先写一条会失败的测试（红），再做最小实现使其通过（绿），最后才整理；测试通过公开接口断言行为，不测内部实现。
- 测试变红、运行报错、依赖装不上时，用 `diagnosing-bugs`：先建可稳定复现的失败回路口（一条能在该 bug 上变红的命令），再二分 / 假设验证，最后修根因；没复现前禁止猜着改。
- 验证必须针对真实产物：原样执行 `## 验证命令`，全绿并贴出最后输出，才可进入阶段 4；失败回到本阶段修复。
- **`poteto-mode` 不是流程强制项**，只作可选参考手册。上游带 `disable-model-invocation: true`，OpenCode 默认不把它暴露给模型，只能由用户显式输入 `@poteto-mode` 加载。它引用的 `principle-*`、`architect`、`arena`、`figure-it-out` 等兄弟 skill 未随仓库同步，不要虚构或声称读过；`scripts/`、`references/bugbot-triage.md` 与 `babysit` / `shipping` / `eval` / `session-pickup` / `worktree-cleanup` 五个 playbook 已从本地剔除，不要引用 `scripts/watch-pr`、`scripts/worktree-audit.sh` 或这些 playbook 的命令。
- `unslop` 同样带 `disable-model-invocation: true`：仅在用户显式 `@unslop` 时按它清理文本；不要声称已自动套用。
- **分工约定**：`tdd` 负责测试写法，`diagnosing-bugs` 负责排错，`unslop` 可选管文本；`code-refactoring` 留到阶段 5 全绿后单独触发，只处理代码结构。

### 阶段 4：本地 ADR 沉淀

- 用 `architecture-decision-records` 判断哪些取舍值得记录、如何写清 Context / Decision / Consequences，再按 `docs/decisions/README.md` 模板在**目标项目**的 `docs/decisions/` 落盘。
- 记录阶段 1–3 中影响长期维护的决策；后续推翻旧决策时新增 ADR，不改写历史。
- 禁止把决策写入外部记忆服务、付费知识库或 Skill 目录内；Skill 目录由上游同步覆盖，不可手改。

### 阶段 5：`code-refactoring` 行为等价瘦身

- 仅在阶段 3 验证全绿后**单独触发** `code-refactoring`；文本清理只在用户显式 `@unslop` 时进行，不在此处连跑。
- 使用 `code-refactoring` 检查代码异味、重复、过度设计与死代码。
- 只做行为等价的删减与整理；每轮删减后重跑 `## 验证命令`，确认行为不变。
- 若瘦身需要改变外部可观察行为，退回阶段 2 更新规格并新增 ADR。

### 交付前自检（全绿才收工）

1. 规格中每条验收标准都有对应测试或可复现命令；`## 验证命令` 已原样执行并通过，最后一次输出已贴出。
2. 关键取舍已写入 `docs/decisions/`，无外部记忆服务依赖。
3. `git diff` 范围与规格一致，没有顺手改无关文件。
4. 瘦身前后 `## 验证命令` 的输出一致，无死代码或临时调试残留。

## 变更边界

- 上游同步的 Skill 位于 `.opencode/skills/`，属于**只读生成物**，不要在其中手改或提交本地补丁。
- 业务代码、规格、ADR 分别归属各自目录，不混写。

## 验证命令

- （待填：一条跑全部自动测试的命令，如 `pytest -q` / `npm test`；阶段 2 结束前必须填好，阶段 3 起原样执行并贴出最后输出。）
