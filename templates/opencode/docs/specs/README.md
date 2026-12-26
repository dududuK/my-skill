# 规格模板（阶段 2 落盘用）

规格分两层，都由 `scripts/spec_archive.py` 校验与合并，**不装 `openspec` CLI、不建 `openspec/` 目录**：

```text
docs/
├── specs/<模块名>/spec.md            # 现行行为唯一事实源（由 archive 合并生成，不手改）
└── changes/                          # 每次改动一份增量提案（模板见 changes/README.md）
    ├── <change-name>/                # 进行中：proposal.md + delta.md + tasks.md
    └── archive/YYYY-MM-DD-<name>/    # 已合并归档，只读历史
```

## 一条需求怎么流转

1. 阶段 1 `grilling` 澄清出结论。
2. 阶段 2 新建 `docs/changes/<change-name>/`，照 `changes/README.md` 写 `proposal.md`、`delta.md`、`tasks.md`；**不直接改 `docs/specs/`**。
3. 阶段 3 `tdd` 按 delta 里的 Scenario 逐条写测试并实现。
4. 验证全绿后执行 `python scripts/spec_archive.py archive <change-name>`：校验通过才把 `ADDED / MODIFIED / REMOVED` 合并进 `docs/specs/<模块>/spec.md`，并把 change 移到 `archive/`。
5. 交付前自检要求 `python scripts/spec_archive.py check --strict` 退出码为 0（无残缺规格、无未归档 change）。

## `docs/specs/<模块名>/spec.md` 长什么样

由 `archive` 生成与维护，结构固定，不需要手写：

```markdown
# <模块名> 规格

> 现行行为唯一事实源。变更先写到 `docs/changes/<name>/delta.md`，再执行 `python scripts/spec_archive.py archive <name>` 合并；不要手改本文件。

## Requirements

### Requirement: <能力名>
系统 SHALL <可验收的行为，不用「尽量」「最好」>。

#### Scenario: <场景名>
- **GIVEN** <前置状态>
- **WHEN** <用户操作或输入>
- **THEN** <可观察的结果>

#### Scenario: <异常场景名>
- **GIVEN** <异常前置状态>
- **WHEN** <触发条件>
- **THEN** <明确的错误行为>
```

## 写法约定

- 每条 Requirement 至少配一个 GIVEN / WHEN / THEN Scenario；脚本会拒绝没有 Scenario 的 Requirement（`REMOVED` 段除外）。
- 强度词：`MUST` 必须、`SHALL` 应当、`SHOULD` 建议；验收标准只用 MUST / SHALL。
- 一个 Requirement 一个名字；同一次 change 里同名 Requirement 不能同时出现在两个段（ADDED / MODIFIED / REMOVED）。
- `ADDED` 的名字必须是 spec 里还没有的；改名 = 同一次 change 里 `ADDED` 新名 + `REMOVED` 旧名。
- 阶段 3 用 `tdd` 把每条 Scenario 逐条变成测试；交付前自检要求「每条验收标准都有对应测试或可复现命令」。
- `验证命令` 必须能原样复跑，不能用「手动点一下」代替。
- 影响长期取舍的内容按阶段 4 另写 `docs/decisions/NNNN-*.md`，不塞进规格里。
- `docs/changes/archive/` 只读，不要改历史；推翻已归档的需求就新建一个 change。
