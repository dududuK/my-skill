# 决策记录（ADR）

本目录存放项目本地决策记录，**不依赖 Hindsight 或任何外部记忆服务**。

命名：`NNNN-<kebab-case-title>.md`，编号从 `0001` 起递增，不复用已删除编号。

## 让决策「被自动想起」的机制

1. 每条 ADR 头部带 frontmatter（`id` / `title` / `status` / `date` / `tags`）。
2. 运行 `python scripts/adr_index.py`，把索引（编号、状态、日期、标题、一句话决策）写回项目根 `AGENTS.md` 的「当前 ADR 索引」区块（`<!-- ADR-INDEX:START -->` 与 `<!-- ADR-INDEX:END -->` 之间）。
3. 索引就嵌在 `AGENTS.md` 里，OpenCode / Codex / Cursor / Copilot 等所有读取 `AGENTS.md` 的工具都会自动看到，**不需要 `opencode.json` 或任何工具专属配置文件**；Claude Code 在 `CLAUDE.md` 里写 `@AGENTS.md` 即可读到同一份内容。索引只有几十行，模型总能看到「有哪些决策」，需要细节时再打开对应 ADR 全文。
4. 被推翻的旧 ADR 把 `status` 改成 `superseded` 并写 `superseded_by: NNNN`，不删除、不改写历史。

## 新建 ADR 模板（复制成 `NNNN-<kebab-title>.md`）

```markdown
---
id: "0007"
title: Use SQLite for the local cache
status: accepted
date: 2026-12-26
tags: [storage, cache]
---

# 0007: Use SQLite for the local cache

## Context

<触发决策的事实、约束与备选方案>

## Decision

<最终选择与明确不做的事；第一句会被摘要进 AGENTS.md 的 ADR 索引，写完整>

## Consequences

<正面与负面后果；若推翻旧决策，链接到被替代的 ADR>

## Verification

<如何验证该决策已落地，例如命令、测试或检查项>
```

`status` 只能是 `proposed` / `accepted` / `superseded` / `rejected`；`tags` 写成 `[a, b]` 或 `a, b`。

## 常用命令

```bash
python scripts/adr_index.py                 # 新增/修改 ADR 后刷新 AGENTS.md 的 ADR 索引区块
python scripts/adr_index.py --check         # 校验索引是否过期、frontmatter 是否合法、标记是否存在（交付前自检用）
python scripts/adr_index.py search <关键词> # 在所有 ADR 里按关键词检索（不区分大小写，命中文件路径与行号）
```

`AGENTS.md` 的索引区块是生成物，不要手改；没有 frontmatter 的 `.md` 会让 `adr_index.py` 直接报错并跳过写入，避免索引与实际决策脱节。`AGENTS.md` 或区块标记缺失时脚本同样非零退出，不会猜测位置写入。
