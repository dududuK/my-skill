#!/usr/bin/env python3
"""Rebuild docs/decisions/INDEX.md from ADR frontmatter and search ADRs.

Stdlib only; no external memory service.

Usage:
    python scripts/adr_index.py                 # rebuild docs/decisions/INDEX.md
    python scripts/adr_index.py --check         # exit 1 when INDEX.md is stale or an ADR is malformed
    python scripts/adr_index.py search <query> [<query> ...]

Exit codes: 0 ok, 1 error / drift, 2 usage error.
"""

import os
import re
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADR_DIR = os.path.join(ROOT, "docs", "decisions")
INDEX = os.path.join(ADR_DIR, "INDEX.md")
SKIP = {"README.md", "INDEX.md"}
REQUIRED = ("id", "title", "status", "date")
STATUSES = {"proposed", "accepted", "superseded", "rejected"}


class AdrError(Exception):
    pass


def rel(path):
    return os.path.relpath(path, ROOT).replace(os.sep, "/")


def read_text(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def write_atomic(path, text):
    directory = os.path.dirname(path)
    os.makedirs(directory, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".adr-", dir=directory)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def split_frontmatter(text, where):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise AdrError("%s: missing frontmatter (need id/title/status/date/tags)" % where)
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            return "\n".join(lines[1:index]), "\n".join(lines[index + 1:])
    raise AdrError("%s: unterminated frontmatter" % where)


def decision_summary(body):
    match = re.search(r"^## Decision\s*$", body, flags=re.M)
    if not match:
        return ""
    for raw in body[match.end():].splitlines():
        line = raw.strip()
        if line.startswith("## "):
            break
        if not line or line.startswith("#") or line.startswith("<!--"):
            continue
        if line.startswith("<") and line.endswith(">"):
            continue
        line = re.sub(r"^[-*]\s+", "", line)
        line = line.replace("**", "").replace("`", "")
        return line[:120] + ("…" if len(line) > 120 else "")
    return ""


def parse_adr(path):
    where = rel(path)
    front, body = split_frontmatter(read_text(path), where)
    meta = {"tags": []}
    for raw in front.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if ":" not in line:
            raise AdrError("%s: bad frontmatter line: %s" % (where, line))
        key, value = line.split(":", 1)
        key, value = key.strip(), value.strip()
        if key == "tags":
            meta["tags"] = [t.strip() for t in value.strip("[]").split(",") if t.strip()]
        else:
            meta[key] = value.strip('"').strip("'")

    missing = [key for key in REQUIRED if not meta.get(key)]
    if missing:
        raise AdrError("%s: frontmatter missing %s" % (where, ", ".join(missing)))
    status = str(meta["status"]).lower()
    if status not in STATUSES:
        raise AdrError("%s: status '%s' must be one of %s" % (where, meta["status"], "/".join(sorted(STATUSES))))
    meta["status"] = status
    meta["summary"] = decision_summary(body)
    meta["file"] = os.path.basename(path)
    return meta


def cell(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def collect():
    entries, errors = [], []
    if not os.path.isdir(ADR_DIR):
        return entries, errors
    for name in sorted(os.listdir(ADR_DIR)):
        if not name.endswith(".md") or name in SKIP:
            continue
        try:
            entries.append(parse_adr(os.path.join(ADR_DIR, name)))
        except AdrError as exc:
            errors.append(str(exc))
    entries.sort(key=lambda e: (re.sub(r"\D", "", e["id"]).zfill(6), e["id"]))
    return entries, errors


def render(entries):
    lines = [
        "# ADR 索引",
        "",
        "> 由 `scripts/adr_index.py` 从各 ADR 的 frontmatter 自动生成，勿手改；新增或修改 ADR 后重跑该脚本。",
        "",
        "| 编号 | 状态 | 日期 | 标题 | 标签 | 决策摘要 |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for entry in entries:
        status = entry["status"]
        if status == "superseded" and entry.get("superseded_by"):
            status = "superseded → %s" % entry["superseded_by"]
        tags = ", ".join(entry["tags"]) or "—"
        lines.append("| [%s](%s) | %s | %s | %s | %s | %s |" % (
            cell(entry["id"]), entry["file"], cell(status), cell(entry["date"]),
            cell(entry["title"]), cell(tags), cell(entry["summary"] or "—")))
    lines.append("")
    return "\n".join(lines)


def cmd_build(check_only):
    entries, errors = collect()
    if errors:
        for error in errors:
            print("ERROR: %s" % error, file=sys.stderr)
        return 1
    content = render(entries)
    if check_only:
        current = read_text(INDEX) if os.path.isfile(INDEX) else None
        if current != content:
            print("ERROR: docs/decisions/INDEX.md is missing or stale; run: python scripts/adr_index.py",
                  file=sys.stderr)
            return 1
        print("ADR index OK (%d entries)" % len(entries))
        return 0
    os.makedirs(ADR_DIR, exist_ok=True)
    write_atomic(INDEX, content)
    print("wrote docs/decisions/INDEX.md (%d entries)" % len(entries))
    return 0


def cmd_search(terms):
    hits = 0
    if not os.path.isdir(ADR_DIR):
        print("no docs/decisions directory", file=sys.stderr)
        return 1
    for name in sorted(os.listdir(ADR_DIR)):
        if not name.endswith(".md") or name in SKIP:
            continue
        path = os.path.join(ADR_DIR, name)
        for lineno, line in enumerate(read_text(path).splitlines(), 1):
            low = line.lower()
            if all(term.lower() in low for term in terms):
                print("%s:%d: %s" % (rel(path), lineno, line.strip()[:200]))
                hits += 1
                break
    if not hits:
        print("no ADR matched: %s" % " ".join(terms), file=sys.stderr)
        return 1
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        if not argv:
            return cmd_build(False)
        if argv[0] == "--check":
            return cmd_build(True)
        if argv[0] == "search":
            if len(argv) < 2:
                print("usage: python scripts/adr_index.py search <query> [<query> ...]", file=sys.stderr)
                return 2
            return cmd_search(argv[1:])
        print(__doc__)
        return 2
    except (AdrError, OSError) as exc:
        print("ERROR: %s" % exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
