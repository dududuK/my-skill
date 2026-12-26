#!/usr/bin/env python3
"""Single-point sync of declared upstream Skill subtrees.

Only reads/writes paths declared in manifest.json. Python 3.9+ stdlib only.

Usage:
    python scripts/sync_skills.py
    python scripts/sync_skills.py --skill grill-me --skill code-refactoring
    python scripts/sync_skills.py --dry-run
    python scripts/sync_skills.py --check

Exit codes: 0 = ok, 1 = error (nothing written on failure), 2 = --check drift.
"""

import argparse
import datetime as dt
import hashlib
import json
import os
import shutil
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, "manifest.json")
REPORT = os.path.join(ROOT, "SYNC_REPORT.md")
TIMEOUT = 30


class SyncError(Exception):
    pass


class GitHub:
    def __init__(self, api_base, raw_base, token=None):
        self.api_base = api_base.rstrip("/")
        self.raw_base = raw_base.rstrip("/")
        self.token = token
        self._trees = {}
        self._commits = {}

    def _get(self, url, accept):
        headers = {
            "Accept": accept,
            "User-Agent": "skill-sync/1.0",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if self.token:
            headers["Authorization"] = "Bearer " + self.token
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                return resp.read()
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                raise SyncError("404 Not Found: %s (upstream path moved or renamed?)" % url)
            raise SyncError("HTTP %s: %s" % (exc.code, url))
        except urllib.error.URLError as exc:
            raise SyncError("network error for %s: %s" % (url, exc.reason))

    def commit(self, repo, ref):
        key = (repo, ref)
        if key not in self._commits:
            url = "%s/repos/%s/commits/%s" % (
                self.api_base, repo, urllib.parse.quote(ref, safe=""))
            data = json.loads(self._get(url, "application/vnd.github+json"))
            self._commits[key] = data["sha"]
        return self._commits[key]

    def tree(self, repo, ref):
        key = (repo, ref)
        if key not in self._trees:
            url = "%s/repos/%s/git/trees/%s?recursive=1" % (
                self.api_base, repo, urllib.parse.quote(ref, safe=""))
            data = json.loads(self._get(url, "application/vnd.github+json"))
            if data.get("truncated"):
                raise SyncError("git tree truncated for %s@%s; refusing partial sync" % (repo, ref))
            self._trees[key] = data["tree"]
        return self._trees[key]

    def raw(self, repo, sha, path):
        quoted = urllib.parse.quote(path, safe="/")
        url = "%s/%s/%s/%s" % (self.raw_base, repo, sha, quoted)
        return self._get(url, "application/octet-stream")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def git_blob_sha1(data):
    header = ("blob %d\0" % len(data)).encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


def tree_digest(files):
    h = hashlib.sha256()
    for rel in sorted(files):
        h.update(rel.encode("utf-8") + b"\0" + sha256(files[rel]).encode("ascii") + b"\0")
    return h.hexdigest()


def is_excluded(rel, patterns):
    for pattern in patterns:
        p = pattern.rstrip("/")
        if rel == p or rel.startswith(p + "/"):
            return True
    return False


def parse_description(text, where):
    if not text.startswith("---\n"):
        raise SyncError("%s: missing YAML frontmatter" % where)
    end = text.find("\n---", 4)
    if end == -1:
        raise SyncError("%s: unterminated YAML frontmatter" % where)
    for line in text[4:end].splitlines():
        if line.startswith("description:"):
            value = line.split(":", 1)[1].strip().strip('"').strip("'")
            if value:
                return value
    raise SyncError("%s: frontmatter has no description" % where)


def adapt_command(spec, repo, sha, source_rel, source_text):
    """Deterministically turn an upstream Claude Code command into a SKILL.md."""
    description = parse_description(source_text, "%s/%s" % (spec["upstream_path"], source_rel))
    body = source_text
    if body.startswith("---\n"):
        end = body.find("\n---", 4)
        if end != -1:
            body = body[end + 4:].lstrip("\n")
    body = body.replace("$ARGUMENTS", "the user's request")
    provenance = ("<!-- Adapted by sync_skills.py from %s@%s:%s/%s -->\n\n"
                  % (repo, sha, spec["upstream_path"], source_rel))
    return ("---\nname: %s\ndescription: %s\n---\n\n%s%s"
            % (spec["id"], description, provenance, body)).encode("utf-8")


def assert_within_root(rel_path):
    full = os.path.normpath(os.path.join(ROOT, rel_path))
    if full != ROOT and not full.startswith(ROOT + os.sep):
        raise SyncError("local_path escapes repository root: %s" % rel_path)
    if full == ROOT:
        raise SyncError("local_path must not be repository root")
    return full


def build_plan(spec, gh):
    """Download and verify a single upstream subtree into memory (no writes)."""
    repo, ref = spec["repo"], spec["ref"]
    prefix = spec["upstream_path"].rstrip("/")
    sha = gh.commit(repo, ref)
    tree = gh.tree(repo, ref)

    blobs = {}
    for entry in tree:
        path = entry["path"]
        if path != prefix and not path.startswith(prefix + "/"):
            continue
        if entry["type"] != "blob":
            continue
        if entry.get("mode") == "120000":
            raise SyncError("%s@%s: refusing symlink %s" % (repo, sha, path))
        rel = path[len(prefix) + 1:]
        blobs[rel] = entry["sha"]

    ep = spec["entrypoint"]
    source = ep["source"]
    target = ep["target"]
    excludes = spec.get("exclude", [])
    if source not in blobs:
        raise SyncError("%s@%s: required entrypoint '%s' not found under %s"
                        % (repo, sha, source, prefix))
    if is_excluded(target, excludes):
        raise SyncError("%s: entrypoint '%s' must not be excluded" % (spec["id"], target))

    files = {}
    for rel, expected_sha in sorted(blobs.items()):
        if rel != source and is_excluded(rel, excludes):
            continue
        data = gh.raw(repo, sha, "%s/%s" % (prefix, rel))
        if git_blob_sha1(data) != expected_sha:
            raise SyncError("integrity mismatch for %s/%s @ %s" % (prefix, rel, sha))
        files[rel] = data

    if ep["mode"] == "adapt-command":
        files[target] = adapt_command(spec, repo, sha, source, files[source].decode("utf-8"))
        if is_excluded(source, excludes):
            del files[source]
    elif ep["mode"] != "upstream":
        raise SyncError("%s: unsupported entrypoint mode '%s'" % (spec["id"], ep["mode"]))

    if target not in files or not files[target].strip():
        raise SyncError("%s: SKILL.md missing or empty after sync; refusing to overwrite" % spec["id"])

    if ep["mode"] == "upstream" and target != source:
        raise SyncError("%s: upstream mode requires target == source" % spec["id"])

    lock = {
        "commit_sha": sha,
        "synced_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "files": len(files),
        "entrypoint_sha256": sha256(files[target]),
        "tree_sha256": tree_digest(files),
    }
    return spec, files, lock


def replace_dir(local_path, files):
    """Stage files outside target, then swap atomically; roll back on failure."""
    parent = os.path.dirname(local_path)
    os.makedirs(parent, exist_ok=True)
    stage = tempfile.mkdtemp(prefix=".sync-stage-", dir=parent)
    old = None
    try:
        for rel, data in files.items():
            dest = os.path.join(stage, rel)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(dest, "wb") as handle:
                handle.write(data)
        if os.path.exists(local_path):
            old = tempfile.mkdtemp(prefix=".sync-old-", dir=parent)
            os.rmdir(old)
            os.rename(local_path, old)
        os.rename(stage, local_path)
        if old:
            shutil.rmtree(old)
    except Exception:
        if os.path.exists(stage):
            shutil.rmtree(stage, ignore_errors=True)
        if old and os.path.exists(old) and not os.path.exists(local_path):
            os.rename(old, local_path)
        raise


def atomic_write_json(path, obj):
    fd, tmp = tempfile.mkstemp(prefix=".manifest-", dir=os.path.dirname(path))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(obj, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def select_specs(manifest, wanted, include_deps):
    by_id = {s["id"]: s for s in manifest["skills"]}
    if not wanted:
        return list(manifest["skills"])
    selected = set()
    stack = list(wanted)
    for item in wanted:
        if item not in by_id:
            raise SyncError("unknown skill id '%s' (available: %s)"
                            % (item, ", ".join(sorted(by_id))))
    while stack:
        sid = stack.pop()
        if sid in selected:
            continue
        selected.add(sid)
        if include_deps:
            stack.extend(by_id[sid].get("dependencies", []))
    return [s for s in manifest["skills"] if s["id"] in selected]


def render_report(rows, now):
    lines = [
        "# Sync Report",
        "",
        "Generated at `%s` by `scripts/sync_skills.py`." % now,
        "",
        "| Skill | Status | Upstream | Commit | Files | SKILL.md SHA-256 (short) |",
        "| --- | --- | --- | --- | ---: | --- |",
    ]
    for row in rows:
        lines.append("| `%s` | %s | `%s@%s` | `%s` | %d | `%s` |" % (
            row["id"], row["status"], row["repo"], row["ref"],
            row["commit_sha"][:12], row["files"], row["entrypoint_sha256"][:12]))
    lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skill", action="append", default=[], help="skill id (repeatable)")
    parser.add_argument("--no-deps", action="store_true", help="do not auto-include dependencies")
    parser.add_argument("--dry-run", action="store_true", help="verify upstream without writing")
    parser.add_argument("--check", action="store_true", help="check upstream commit drift only")
    args = parser.parse_args()

    try:
        with open(MANIFEST, encoding="utf-8") as handle:
            manifest = json.load(handle)
        specs = select_specs(manifest, args.skill, not args.no_deps)
        gh = GitHub(manifest["api_base"], manifest["raw_base"], os.environ.get("GITHUB_TOKEN"))

        # Phase 1: fetch and verify everything before touching the working tree.
        plans = []
        for spec in specs:
            if args.check:
                sha = gh.commit(spec["repo"], spec["ref"])
                prev = (spec.get("lock") or {}).get("commit_sha")
                drift = prev != sha
                print("%s: %s (%s -> %s)" % (spec["id"], "DRIFT" if drift else "OK", prev, sha[:12]))
                if drift:
                    return 2
                continue
            plans.append(build_plan(spec, gh))

        if args.check or args.dry_run:
            for spec, files, lock in plans:
                prev = spec.get("lock") or {}
                status = "unchanged" if prev.get("tree_sha256") == lock["tree_sha256"] else "update"
                print("%s: %s -> %s (%d files)" % (spec["id"], status, lock["commit_sha"][:12], lock["files"]))
            return 0

        # Phase 2: apply staged changes and update lock metadata.
        now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        rows = []
        changed = 0
        for spec, files, lock in plans:
            prev = spec.get("lock") or {}
            status = "unchanged" if prev.get("tree_sha256") == lock["tree_sha256"] else (
                "added" if not prev else "updated")
            if status != "unchanged":
                replace_dir(assert_within_root(spec["local_path"]), files)
                spec["lock"] = lock
                changed += 1
            rows.append(dict(lock, id=spec["id"], repo=spec["repo"], ref=spec["ref"], status=status))
            print("%s: %s" % (spec["id"], status))

        if changed:
            atomic_write_json(MANIFEST, manifest)
        report = render_report(rows, now)
        with open(REPORT, "w", encoding="utf-8") as handle:
            handle.write(report)
        summary = os.environ.get("GITHUB_STEP_SUMMARY")
        if summary:
            with open(summary, "a", encoding="utf-8") as handle:
                handle.write(report)
        print("changed=%d total=%d" % (changed, len(rows)))
        return 0
    except (SyncError, OSError, ValueError, KeyError) as exc:
        print("ERROR: %s" % exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
