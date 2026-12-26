#!/usr/bin/env python3
"""Validate and merge spec deltas for docs/specs + docs/changes.

Stdlib only; no OpenSpec CLI, no Node, no network.

Layout (relative to the project root):

    docs/specs/<module>/spec.md      current truth, maintained by this script
    docs/changes/<name>/delta.md     pending delta (ADDED / MODIFIED / REMOVED)
    docs/changes/archive/...         merged changes, read-only history

Usage:
    python scripts/spec_archive.py check [--strict]
    python scripts/spec_archive.py archive <change-name>

Exit codes: 0 ok, 1 validation or IO error, 2 usage error.
"""

import argparse
import datetime as dt
import os
import re
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPECS = os.path.join(ROOT, "docs", "specs")
CHANGES = os.path.join(ROOT, "docs", "changes")
ARCHIVE = os.path.join(CHANGES, "archive")

REQ_RE = re.compile(r"^### Requirement:\s*(.+?)\s*$")
SECTION_RE = re.compile(r"^## (ADDED|MODIFIED|REMOVED) Requirements\s*$")
SLUG_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
SCENARIO_SPLIT = re.compile(r"^#### Scenario:\s*(.+?)\s*$", re.M)
GWT = ("GIVEN", "WHEN", "THEN")


class SpecError(Exception):
    pass


def rel(path):
    return os.path.relpath(path, ROOT).replace(os.sep, "/")


def read_text(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def write_atomic(path, text):
    directory = os.path.dirname(path)
    os.makedirs(directory, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".spec-", dir=directory)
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
        raise SpecError("%s: missing frontmatter (need 'module: <name>')" % where)
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            meta = {}
            for raw in lines[1:index]:
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                if ":" not in line:
                    raise SpecError("%s: bad frontmatter line: %s" % (where, line))
                key, value = line.split(":", 1)
                meta[key.strip()] = value.strip().strip('"').strip("'")
            return meta, "\n".join(lines[index + 1:])
    raise SpecError("%s: unterminated frontmatter" % where)


def validate_requirement(name, block, where, need_scenarios=True):
    errors = []
    body = block.split("\n", 1)[1] if "\n" in block else ""
    parts = SCENARIO_SPLIT.split(body)
    scenarios = 0
    for index in range(1, len(parts), 2):
        scenarios += 1
        sname = parts[index]
        sbody = (parts[index + 1] if index + 1 < len(parts) else "").upper()
        missing = [token for token in GWT if token not in sbody]
        if missing:
            errors.append("%s: Requirement '%s' Scenario '%s' missing %s"
                          % (where, name, sname, "/".join(missing)))
    if need_scenarios and scenarios == 0:
        errors.append("%s: Requirement '%s' has no '#### Scenario:' block (need GIVEN/WHEN/THEN)"
                      % (where, name))
    if not body.strip() and need_scenarios:
        errors.append("%s: Requirement '%s' body is empty" % (where, name))
    return errors


def parse_spec(text, where):
    preamble, reqs, cur_name, cur_lines, errors = [], {}, None, [], []

    def flush():
        nonlocal cur_name, cur_lines
        if cur_name is not None:
            reqs[cur_name] = "\n".join(cur_lines).strip("\n")
        cur_name, cur_lines = None, []

    for line in text.splitlines():
        match = REQ_RE.match(line)
        if match:
            flush()
            name = match.group(1)
            if name in reqs:
                errors.append("%s: duplicate Requirement '%s'" % (where, name))
            cur_name, cur_lines = name, [line]
        elif cur_name is None:
            preamble.append(line)
        else:
            cur_lines.append(line)
    flush()
    return "\n".join(preamble), reqs, errors


def parse_delta(path):
    where = rel(path)
    meta, body = split_frontmatter(read_text(path), where)
    module = meta.get("module", "").strip()
    if not module:
        raise SpecError("%s: frontmatter must declare 'module: <module-name>'" % where)
    if not SLUG_RE.match(module):
        raise SpecError("%s: module '%s' must be a plain slug (a-z0-9._-)" % (where, module))

    sections = {"ADDED": {}, "MODIFIED": {}, "REMOVED": {}}
    cur_section, cur_name, cur_lines, errors = None, None, [], []

    def flush():
        nonlocal cur_name, cur_lines
        if cur_name is not None and cur_section is not None:
            sections[cur_section][cur_name] = "\n".join(cur_lines).strip("\n")
        cur_name, cur_lines = None, []

    for line in body.splitlines():
        sec = SECTION_RE.match(line)
        if sec:
            flush()
            cur_section = sec.group(1)
            continue
        req = REQ_RE.match(line)
        if req:
            flush()
            name = req.group(1)
            if cur_section is None:
                errors.append("%s: Requirement '%s' appears before an '## ADDED/MODIFIED/REMOVED Requirements' heading"
                              % (where, name))
                continue
            if name in sections[cur_section]:
                errors.append("%s: duplicate Requirement '%s' in %s" % (where, name, cur_section))
                continue
            cur_name, cur_lines = name, [line]
            continue
        if cur_name is not None:
            cur_lines.append(line)
    flush()

    if errors:
        raise SpecError("; ".join(errors))
    if sum(len(sec) for sec in sections.values()) == 0:
        raise SpecError("%s: no Requirements declared under ADDED/MODIFIED/REMOVED" % where)
    return module, sections


def validate_delta(sections, spec_reqs, where, spec_label):
    errors, seen = [], {}
    for section in ("ADDED", "MODIFIED", "REMOVED"):
        for name, block in sections[section].items():
            if name in seen:
                errors.append("%s: Requirement '%s' appears in both %s and %s sections"
                              % (where, name, seen[name], section))
            seen[name] = section
            errors.extend(validate_requirement(name, block, where, section != "REMOVED"))
            if section == "ADDED" and name in spec_reqs:
                errors.append("%s: ADDED Requirement '%s' already exists in %s (use MODIFIED)"
                              % (where, name, spec_label))
            if section in ("MODIFIED", "REMOVED") and name not in spec_reqs:
                errors.append("%s: %s Requirement '%s' not found in %s"
                              % (where, section, name, spec_label))
    return errors


def apply_sections(spec_reqs, sections):
    merged = dict(spec_reqs)
    for name, block in sections["ADDED"].items():
        merged[name] = block
    for name, block in sections["MODIFIED"].items():
        merged[name] = block
    for name in sections["REMOVED"]:
        merged.pop(name, None)
    return merged


def default_preamble(module):
    return ("# %s 规格\n\n"
            "> 现行行为唯一事实源。变更先写到 `docs/changes/<name>/delta.md`，"
            "再执行 `python scripts/spec_archive.py archive <name>` 合并；不要手改本文件。\n\n"
            "## Requirements" % module)


def compose_spec(preamble, reqs):
    head = preamble.rstrip()
    body = "\n\n".join(block.strip() for block in reqs.values())
    if not body:
        return head + "\n"
    return head + "\n\n" + body + "\n"


def cmd_archive(name):
    if not SLUG_RE.match(name):
        raise SpecError("change name '%s' must be a plain slug (a-z0-9._-)" % name)
    change_dir = os.path.join(CHANGES, name)
    if not os.path.isdir(change_dir):
        raise SpecError("change '%s' not found under docs/changes/" % name)
    delta_path = os.path.join(change_dir, "delta.md")
    if not os.path.isfile(delta_path):
        raise SpecError("docs/changes/%s/delta.md is missing" % name)

    module, sections = parse_delta(delta_path)
    spec_path = os.path.join(SPECS, module, "spec.md")
    spec_label = "docs/specs/%s/spec.md" % module
    old_exists = os.path.isfile(spec_path)
    old_text = read_text(spec_path) if old_exists else ""
    if old_exists:
        preamble, spec_reqs, spec_errors = parse_spec(old_text, spec_label)
        if spec_errors:
            raise SpecError("; ".join(spec_errors))
    else:
        preamble, spec_reqs = default_preamble(module), {}

    errors = validate_delta(sections, spec_reqs, rel(delta_path), spec_label)
    if errors:
        raise SpecError("refusing to merge:\n  - " + "\n  - ".join(errors))

    merged = apply_sections(spec_reqs, sections)
    new_text = compose_spec(preamble, merged)

    today = dt.date.today().isoformat()
    os.makedirs(ARCHIVE, exist_ok=True)
    dest = os.path.join(ARCHIVE, "%s-%s" % (today, name))
    if os.path.exists(dest):
        raise SpecError("archive destination already exists: %s" % rel(dest))

    os.makedirs(os.path.dirname(spec_path), exist_ok=True)
    write_atomic(spec_path, new_text)
    try:
        os.rename(change_dir, dest)
    except OSError:
        if old_exists:
            write_atomic(spec_path, old_text)
        else:
            os.remove(spec_path)
        raise

    counts = "ADDED %d / MODIFIED %d / REMOVED %d" % (
        len(sections["ADDED"]), len(sections["MODIFIED"]), len(sections["REMOVED"]))
    note = ("# Archived change: %s\n\n"
            "- Archived at: %s\n"
            "- Module: %s\n"
            "- Applied: %s\n"
            "- Merged into: `%s`\n"
            "- Source delta: `delta.md`\n" % (name, today, module, counts, spec_label))
    write_atomic(os.path.join(dest, "ARCHIVE.md"), note)

    print("archived %s -> %s" % (name, rel(dest)))
    print("  merged into %s (%s)" % (spec_label, counts))
    print("  requirements now: %d" % len(merged))
    return 0


def cmd_check(strict):
    errors = []
    spec_files = req_total = 0
    if os.path.isdir(SPECS):
        for entry in sorted(os.listdir(SPECS)):
            module_dir = os.path.join(SPECS, entry)
            if not os.path.isdir(module_dir) or entry.startswith("."):
                continue
            spec_path = os.path.join(module_dir, "spec.md")
            if not os.path.isfile(spec_path):
                errors.append("docs/specs/%s: missing spec.md" % entry)
                continue
            spec_files += 1
            preamble, reqs, spec_errors = parse_spec(read_text(spec_path), rel(spec_path))
            errors.extend(spec_errors)
            req_total += len(reqs)
            for name, block in reqs.items():
                errors.extend(validate_requirement(name, block, rel(spec_path), True))

    open_changes = []
    if os.path.isdir(CHANGES):
        for entry in sorted(os.listdir(CHANGES)):
            change_dir = os.path.join(CHANGES, entry)
            if entry == "archive" or not os.path.isdir(change_dir) or entry.startswith("."):
                continue
            delta_path = os.path.join(change_dir, "delta.md")
            if not os.path.isfile(delta_path):
                errors.append("docs/changes/%s: missing delta.md" % entry)
                continue
            open_changes.append(entry)
            try:
                module, sections = parse_delta(delta_path)
            except SpecError as exc:
                errors.append(str(exc))
                continue
            spec_path = os.path.join(SPECS, module, "spec.md")
            spec_label = "docs/specs/%s/spec.md" % module
            if os.path.isfile(spec_path):
                _, spec_reqs, spec_errors = parse_spec(read_text(spec_path), spec_label)
                errors.extend(spec_errors)
            else:
                spec_reqs = {}
                spec_label += " (new module)"
            errors.extend(validate_delta(sections, spec_reqs, rel(delta_path), spec_label))

    print("specs: %d file(s), %d requirement(s); open changes: %d"
          % (spec_files, req_total, len(open_changes)))
    for change in open_changes:
        print("  open change: %s" % change)
    if errors:
        for error in errors:
            print("ERROR: %s" % error, file=sys.stderr)
        return 1
    if strict and open_changes:
        print("ERROR: %d unarchived change(s) remain; run 'python scripts/spec_archive.py archive <name>'"
              % len(open_changes), file=sys.stderr)
        return 1
    print("OK")
    return 0


def main():
    parser = argparse.ArgumentParser(description="Validate / merge docs/changes deltas into docs/specs.")
    sub = parser.add_subparsers(dest="command")
    check = sub.add_parser("check", help="validate specs and open changes")
    check.add_argument("--strict", action="store_true", help="fail when any change is still unarchived")
    archive = sub.add_parser("archive", help="merge a change delta into its spec and archive it")
    archive.add_argument("name", help="change directory name under docs/changes/")
    if not sys.argv[1:]:
        parser.print_help()
        return 2
    args = parser.parse_args()
    try:
        if args.command == "check":
            return cmd_check(args.strict)
        if args.command == "archive":
            return cmd_archive(args.name)
        parser.print_help()
        return 2
    except (SpecError, OSError) as exc:
        print("ERROR: %s" % exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
