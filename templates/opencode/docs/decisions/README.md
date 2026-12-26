# 决策记录（ADR）

本目录存放项目本地决策记录，**不依赖 Hindsight 或任何外部记忆服务**。

命名：`NNNN-<kebab-case-title>.md`，编号从 `0001` 起递增，不复用已删除编号。

复制以下模板新建文件：

```markdown
# NNNN: <决策标题>

- 日期：YYYY-MM-DD
- 状态：proposed | accepted | superseded

## Context

<触发决策的事实、约束与备选方案>

## Decision

<最终选择与明确不做的事>

## Consequences

<正面与负面后果；若推翻旧决策，链接到被替代的 ADR>

## Verification

<如何验证该决策已落地，例如命令、测试或检查项>
```
