# 规格模板（阶段 2 落盘用）

**落盘位置**：在业务项目里建 `docs/specs/<模块名>/spec.md`，一个模块一份。
不要写进 `.opencode/skills/`（那是上游同步的只读生成物）。

本模板借用 OpenSpec 的 Requirement / Scenario 写法，但不装 `openspec` CLI、不建 `openspec/` 目录，零依赖。

## 复制下面这段到 `docs/specs/<模块名>/spec.md`

```markdown
# <模块名> 规格

- 状态：draft
- 对应阶段 1 的决策：#<编号或简述>

## 做什么（Scope）

- <一句话说清这次要交付的行为>

## 不做什么（Out of Scope）

- <明确排除项，防止阶段 3 扩大范围>

## 验证命令

- <一条能原样复跑的命令，如 `pytest -q` / `npm test`；阶段 3 起必须全绿>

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

- 每条 Requirement 至少配一个 GIVEN / WHEN / THEN Scenario，写成能直接照着断言的样子。
- 强度词：`MUST` 必须、`SHALL` 应当、`SHOULD` 建议；验收标准只用 MUST / SHALL。
- 阶段 3 用 `tdd` 把这些 Scenario 逐条变成测试；交付前自检要求「每条验收标准都有对应测试或可复现命令」。
- `验证命令` 必须能原样复跑，不能用「手动点一下」代替；阶段 3 退出前原样执行并把最后一次输出贴进回复。项目根 `AGENTS.md` 还没有 `## 验证命令` 时，这里就是它的来源，阶段 3 第一步先搭好测试运行器。
- 规格变更直接改这份文件；影响长期取舍时按阶段 4 另写 `docs/decisions/NNNN-*.md`，不把决策塞进规格里。
