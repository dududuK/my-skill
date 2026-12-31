# AGENTS.md — 通用五阶段闸门规范

本文件放在项目根目录，是所有编码 agent 的通用入口：OpenCode / Codex / Cursor / Copilot 等会自动读取；Claude Code 可在 `CLAUDE.md` 里写一行 `@AGENTS.md` 引入。
所有 Skill 均为标准的 `SKILL.md` 目录结构，放到你所用 agent 的 skills 目录即可（如 OpenCode 的 `.opencode/skills/<skill-id>/SKILL.md`），不依赖任何工具专属配置文件。

## 记忆策略（本地优先）

**不接入付费 Hindsight，不引入任何外部记忆服务，不在仓库中部署记忆后端。**
项目决策一律以 ADR 文件沉淀在**项目本地** `docs/decisions/`，并靠「常驻索引」保证会被想起：

- 文件名：`NNNN-<kebab-case-title>.md`（如 `0002-use-local-adr.md`），编号递增不复用。
- 每条 ADR 必须带 frontmatter：`id` / `title` / `status`（proposed|accepted|superseded|rejected）/ `date` / `tags`；正文含 Context / Decision / Consequences / Verification 四段。模板见 `docs/decisions/README.md`。
- 常驻的 ADR 索引：运行 `python scripts/adr_index.py` 会把索引写回本文件下方的「当前 ADR 索引」区块（`<!-- ADR-INDEX:START/END -->` 之间，勿手改）。索引嵌在 `AGENTS.md` 内，任何读取本文件的工具都会自动看到，不需要 `opencode.json` 或任何工具专属配置。
- 动手改代码或做架构取舍前，先看下面的「当前 ADR 索引」：命中主题就打开对应 ADR 全文；正文记不清时用 `python scripts/adr_index.py search <关键词>` 检索。
- 时机：阶段 4 必须落盘并重跑 `adr_index.py`；后续推翻旧决策时新增 ADR，旧 ADR 标 `status: superseded` + `superseded_by: NNNN`，不改写历史。

## 当前 ADR 索引（自动生成，勿手改）

<!-- ADR-INDEX:START -->
<!-- 由 scripts/adr_index.py 从各 ADR frontmatter 生成，勿手改；新增或修改 ADR 后重跑该脚本 -->
- （暂无 ADR；在 docs/decisions/ 新建 NNNN-*.md 后重跑 `python scripts/adr_index.py`）
<!-- ADR-INDEX:END -->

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
| 2. 规格 | `docs/changes/` 模板 + `scripts/spec_archive.py`（无 CLI） | 阶段 1 的确认结论 | `docs/changes/<name>/` 三件套落盘，`python scripts/spec_archive.py check` 退出码 0；每条 Requirement 都有 GIVEN/WHEN/THEN Scenario |
| 3. 开发验证 | `tdd`（测试闭环；接口存疑时查 `codebase-design`）+ `diagnosing-bugs`（排障）+ `ponytail`（可选：最小完整改动）；`unslop` 仅作可选文本清理 | 阶段 2 的规格与验证命令 | 最小变更实现完成；项目 `## 验证命令` 原样执行全绿并贴出真实输出 |
| 4. 决策沉淀 | `architecture-decision-records` + `docs/decisions/` + `scripts/adr_index.py` | 阶段 1–3 的关键取舍 | 新增或更新 ADR（含 frontmatter），`python scripts/adr_index.py --check` 退出码 0 |
| 5. 行为等价瘦身 | `code-refactoring`（可选先跑 `code-review` 双轴审查） | 阶段 3 的可运行代码与验证结果 | 删除冗余/抽象/死代码后，原有行为与验证结果完全等价；`python scripts/spec_archive.py archive <name>` 合并 delta 并归档，`check --strict` 退出码 0 |

### 阶段 1：`grilling` 澄清

- 直接用 `grilling`：按设计树分轮提问，每轮给出推荐答案，等用户回答后重算 frontier（不经过 `grill-me` 转发壳）。
- 环境事实自己查（文件系统、工具、代码），只把**决策**交给用户；关键取舍不能靠「都行」蒙混过关。
- 禁止在 frontier 为空、用户确认达成共识前写实现代码。

### 阶段 2：规格增量（`docs/changes/`）

- 不再直接编辑 `docs/specs/<模块>/spec.md`。每次需求新建 `docs/changes/<change-name>/`：`proposal.md`（为什么改 / 范围 / 不做什么 / 验证命令）、`delta.md`（frontmatter `module:` + `## ADDED / MODIFIED / REMOVED Requirements`）、`tasks.md`（实施清单）。模板见 `docs/changes/README.md`。
- `delta.md` 每条 Requirement 至少一个 GIVEN / WHEN / THEN Scenario，供阶段 3 用 `tdd` 逐条转成测试；`ADDED` 用新名字，`MODIFIED` / `REMOVED` 必须命中 `docs/specs/` 里现存的名字。
- 明确「不做什么」写进 `proposal.md`，防止阶段 3 扩大范围。
- 在 `proposal.md` 的 `## 验证命令` 写明本模块的验证方式；若项目根 `## 验证命令` 尚未建立，阶段 2 不通过。
- 退出条件：三件套就位且 `python scripts/spec_archive.py check` 退出码 0（语法与一致性通过；此时允许 change 未归档）。
- 规格的「累积」靠归档完成：阶段 3 验证全绿后（或交付前）执行 `python scripts/spec_archive.py archive <change-name>`，脚本才把 delta 合并进 `docs/specs/<模块>/spec.md` 并移入 `docs/changes/archive/`；校验失败会非零退出且不写任何文件。

### 阶段 3：`tdd` 开发验证（`diagnosing-bugs` 排障）

- 先声明数据形状，再写代码；跨函数边界用最小结构，不提前抽象；只做满足规格的最小改动。
- 用 `tdd` 建立测试闭环：先写一条会失败的测试（红），再做最小实现使其通过（绿），最后才整理；测试通过公开接口断言行为，不测内部实现。
- 接口形状本身存疑（模块该多深、接缝放哪、接口该暴露什么）时，按 `tdd` 指引加载 `codebase-design` 的词汇（module / interface / depth / seam / adapter / leverage / locality）；它是参考字典，不是要跑一遍的流程。
- 测试变红、运行报错、依赖装不上时，用 `diagnosing-bugs`：先建可稳定复现的失败回路口（一条能在该 bug 上变红的命令），再二分 / 假设验证，最后修根因；没复现前禁止猜着改。
- 验证必须针对真实产物：原样执行 `## 验证命令`，全绿并贴出最后输出，才可进入阶段 4；失败回到本阶段修复。
- `ponytail`（可选，不改变闸门）：需要“最小完整改动 / 少写代码”时加载；先读清改动范围，再按阶梯选最简可行方案；不得削减信任边界校验、错误处理、安全、无障碍与测试；有已知上限的捷径写 `shortcut: <上限>, <何时升级>`。
- `ponytail-review`（改动只读审查）、`ponytail-audit`（全仓只读审查）、`ponytail-debt`（收集 `shortcut:` 注释台账）、`ponytail-gain`（收益展示）均可按需调用；`ponytail-task-to-pr` 会推送 GitHub、创建 PR 并多轮评审，仅在用户显式点名时运行，不纳入五阶段闸门。
- `unslop` 带 `disable-model-invocation: true`：仅在用户显式 `@unslop` 时按它清理文本；不要声称已自动套用。它未引用任何兄弟 skill，独立可用。
- **分工约定**：`tdd` 负责测试写法（接口形状存疑时查 `codebase-design`），`diagnosing-bugs` 负责排错，`ponytail` 可选负责最小完整改动，`unslop` 可选管文本；`code-review` 可选做只读的「标准 + 规格」双轴审查；`code-refactoring` 留到阶段 5 全绿后单独触发，只处理代码结构。

### 阶段 4：本地 ADR 沉淀

- 用 `architecture-decision-records` 判断哪些取舍值得记录、如何写清 Context / Decision / Consequences，再按 `docs/decisions/README.md` 模板在**目标项目**的 `docs/decisions/` 落盘（含 frontmatter：`id` / `title` / `status` / `date` / `tags`）。
- 落盘后运行 `python scripts/adr_index.py` 把最新索引写回本文件的「当前 ADR 索引」区块；交付前用 `python scripts/adr_index.py --check` 确认索引不过期。
- 记录阶段 1–3 中影响长期维护的决策；后续推翻旧决策时新增 ADR，旧 ADR 标 `status: superseded` + `superseded_by: NNNN`，不改写历史。
- 禁止把决策写入外部记忆服务、付费知识库或 Skill 目录内；Skill 目录由上游同步覆盖，不可手改。
- 动手前若涉及「当前 ADR 索引」里已有的主题，先打开对应 ADR 再决策，避免重复踩坑或与既有决策矛盾。

### 阶段 5：`code-refactoring` 行为等价瘦身

- 仅在阶段 3 验证全绿后**单独触发** `code-refactoring`；文本清理只在用户显式 `@unslop` 时进行，不在此处连跑。
- 瘦身前可选跑 `ponytail-review`（仅看当前改动）或 `ponytail-audit`（全仓）做只读质量审查；`ponytail-debt` 用于汇总遗留 `shortcut:`；`ponytail-gain` 仅展示基准数字。
- 可选：瘦身前用 `code-review` 从 Standards（是否符合仓库规范）与 Spec（是否匹配 `docs/specs/` 或本期 delta）两轴做只读审查，发现的问题回阶段 2/3 修正；它不替代本阶段的瘦身。
- 使用 `code-refactoring` 检查代码异味、重复、过度设计与死代码。
- 只做行为等价的删减与整理；每轮删减后重跑 `## 验证命令`，确认行为不变。
- 瘦身与验证全绿后收口规格：`python scripts/spec_archive.py archive <change-name>` 合并 delta、归档提案，再跑 `python scripts/spec_archive.py check --strict` 确认没有未归档 change。
- 若瘦身需要改变外部可观察行为，退回阶段 2 新建 change 更新规格并新增 ADR（不手改已归档的规格/历史）。

### 交付前自检（全绿才收工）

1. 规格中每条验收标准都有对应测试或可复现命令；`## 验证命令` 已原样执行并通过，最后一次输出已贴出。
2. 本轮 change 已归档：`python scripts/spec_archive.py check --strict` 退出码 0（无未归档 change、无残缺 Requirement）。
3. 关键取舍已写入 `docs/decisions/`（含 frontmatter），`python scripts/adr_index.py --check` 退出码 0，无外部记忆服务依赖。
4. `git diff` 范围与规格一致，没有顺手改无关文件。
5. 瘦身前后 `## 验证命令` 的输出一致，无死代码或临时调试残留。

## 变更边界

- 上游同步的 Skill 位于 agent 的 skills 目录（如 `.opencode/skills/`），属于**只读生成物**，不要在其中手改或提交本地补丁。
- 业务代码、规格、ADR 分别归属各自目录，不混写。

## 验证命令

- （待填：一条跑全部自动测试的命令，如 `pytest -q` / `npm test`；阶段 2 结束前必须填好，阶段 3 起原样执行并贴出最后输出。）
