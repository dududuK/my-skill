# 变更提案模板（阶段 2 落盘用）

一次需求改动建一个目录：`docs/changes/<change-name>/`，kebab-case 命名（如 `add-password-login`）。
里面三份文件，缺 `delta.md` 会被 `scripts/spec_archive.py check` 报错：

```text
docs/changes/add-password-login/
├── proposal.md   # 为什么改、范围、明确不做什么
├── delta.md      # 规格增量（脚本唯一读取的文件）
└── tasks.md      # 实施清单，逐条能对应到 tdd 的测试
```

## `proposal.md`（照抄填入）

```markdown
# add-password-login

## 为什么（Why）

- <这次要解决的问题、背景、对应阶段 1 的决策>

## 范围（Scope）

- <一句话说清这次要交付的行为>

## 不做什么（Out of Scope）

- <明确排除项，防止阶段 3 扩大范围>

## 验证命令

- <本模块能原样复跑的命令，如 `pytest -q tests/test_auth.py`>
```

## `delta.md`（脚本读取，格式必须合法）

```markdown
---
module: auth
---

# add-password-login 规格增量

## ADDED Requirements

### Requirement: Password login
系统 SHALL 允许已注册用户用邮箱和密码登录。

#### Scenario: 正确凭据登录成功
- **GIVEN** 用户已注册
- **WHEN** 提交正确邮箱与密码
- **THEN** 返回会话令牌

## MODIFIED Requirements

### Requirement: <spec 里已有的 Requirement 名>
<完整替换后的正文，不是 diff 片段>

#### Scenario: <场景名>
- **GIVEN** ...
- **WHEN** ...
- **THEN** ...

## REMOVED Requirements

### Requirement: <spec 里已有的 Requirement 名>
- **Reason**: <为什么删掉；可以指向替代它的 Requirement>
```

`delta.md` 规则（`scripts/spec_archive.py` 会校验）：

- frontmatter 必填 `module: <模块名>`，对应 `docs/specs/<模块名>/spec.md`；模块还不存在时，`archive` 会自动创建骨架。
- 三段的标题必须原样写成 `## ADDED Requirements` / `## MODIFIED Requirements` / `## REMOVED Requirements`；空段可以省略。
- `ADDED`：名字不能已存在于 spec；`MODIFIED` / `REMOVED`：名字必须已存在于 spec。
- `ADDED` / `MODIFIED` 的每条 Requirement 至少一个 `#### Scenario:` 且内含 `GIVEN` / `WHEN` / `THEN`；`REMOVED` 不要求 Scenario。
- 一个 change 可以只改一个模块；要同时改多个模块就拆成多个 change。

## `tasks.md`（照抄填入）

```markdown
# add-password-login 任务清单

- [ ] 写失败测试：正确凭据登录成功（对应 Scenario 1）
- [ ] 实现最小登录逻辑使测试转绿
- [ ] 补异常场景测试并实现
- [ ] 原样执行 `## 验证命令` 并记录输出
- [ ] `python scripts/spec_archive.py archive add-password-login`
```

## 常用命令

```bash
python scripts/spec_archive.py check            # 校验文档语法与一致性（允许有未归档 change）
python scripts/spec_archive.py check --strict   # 交付前：还要求没有未归档 change
python scripts/spec_archive.py archive <name>   # 合并 delta 进 spec 并归档，失败不改任何文件
```

`archive` 先校验全部条目再一次性落盘：任何一条 Requirement 不合格、名字冲突或目标不存在，都会非零退出且 `docs/specs/` 保持原样。
