"""Lesson metadata: parse front matter, validate it, and generate the roadmap table.

Implemented lessons carry a small YAML-subset front matter block. Topics that
are not written yet live in curriculum/planned.toml. The status table in
docs/roadmap.md is generated from both and checked for staleness.

Usage (from the repository root):
  python scripts/host/curriculum.py check            # validate metadata + roadmap
  python scripts/host/curriculum.py roadmap --write  # regenerate the roadmap table
  python scripts/host/curriculum.py next             # lessons you can start now
"""

import argparse
import re
import sys
import tomllib
from pathlib import Path

STATUSES = ("planned", "draft", "ready", "needs-revision", "deprecated")
DIFFICULTIES = ("beginner", "intermediate", "advanced")
VALIDATIONS = ("not-applicable", "not-tested", "passed", "failed", "blocked")
REQUIRED = ("id", "title", "domain", "status", "difficulty", "platforms", "validation")
BEGIN = "<!-- BEGIN GENERATED: lesson-status -->"
END = "<!-- END GENERATED: lesson-status -->"
LESSON_GLOB = "[0-9][0-9]-*/[0-9][0-9]-*.md"


class MetadataError(ValueError):
    pass


def parse_front_matter(text):
    """Return (metadata dict, body) for a restricted YAML subset, or (None, text).

    Supported: `key: value`, `key: [a, b]`, and one level of nested mapping
    (`key:` followed by two-space-indented `sub: value` lines).
    """
    match = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
    if not match:
        return None, text
    data, current = {}, None
    for number, line in enumerate(match.group(1).split("\n"), start=2):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        nested = re.fullmatch(r"  (\S[^:]*): ?(.*)", line)
        top = re.fullmatch(r"([A-Za-z_][\w-]*):[ ]?(.*)", line)
        if nested and current is not None:
            data[current][nested.group(1).strip()] = _scalar(nested.group(2))
        elif top:
            key, value = top.groups()
            value = re.sub(r"(^|\s+)#.*$", "", value).strip()  # inline comment
            if value == "":
                data[key], current = {}, key
            else:
                data[key], current = _scalar(value), None
        else:
            raise MetadataError(f"front matter line {number}: cannot parse {line!r}")
    return data, text[match.end():]


def _scalar(value):
    value = value.strip()
    if value[:1] not in "\"'":
        value = re.sub(r"\s+#.*$", "", value)  # inline comment
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1].strip()
        return [_scalar(item) for item in inner.split(",")] if inner else []
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def load_planned(root):
    path = root / "curriculum/planned.toml"
    if not path.is_file():
        return None
    return tomllib.loads(path.read_text())


def load_lessons(root, docs):
    """Return ({id: record}, errors). Each record keeps its source path."""
    lessons, errors = {}, []
    for path in sorted(docs.glob(LESSON_GLOB)):
        rel = path.relative_to(root)
        try:
            meta, _ = parse_front_matter(path.read_text())
        except MetadataError as error:
            errors.append(f"{rel}: {error}")
            continue
        if meta is None:
            errors.append(f"{rel}: missing front matter")
            continue
        meta["_path"] = path
        lesson_id = meta.get("id", "")
        if lesson_id in lessons:
            errors.append(f"{rel}: duplicate id {lesson_id}")
        lessons[lesson_id] = meta
    return lessons, errors


def _as_list(value):
    return value if isinstance(value, list) else [value]


def validate_records(records, domains, platforms, label):
    """Validate lesson/planned records already keyed by id. Return error strings."""
    errors = []
    for lesson_id, meta in records.items():
        where = f"{label(meta)}"
        for key in REQUIRED:
            if key not in meta and not (meta.get("_planned") and key == "validation"):
                errors.append(f"{where}: missing field {key}")
        if meta.get("status") not in STATUSES:
            errors.append(f"{where}: invalid status {meta.get('status')!r}")
        if meta.get("difficulty") not in DIFFICULTIES:
            errors.append(f"{where}: invalid difficulty {meta.get('difficulty')!r}")
        if meta.get("domain") not in domains:
            errors.append(f"{where}: unknown domain {meta.get('domain')!r}")
        plats = _as_list(meta.get("platforms", []))
        for platform in plats:
            if platform not in platforms:
                errors.append(f"{where}: unknown platform {platform!r}")
        validation = meta.get("validation", {})
        evidence = meta.get("evidence", {})
        if not isinstance(validation, dict) or not isinstance(evidence, dict):
            errors.append(f"{where}: validation/evidence must be platform mappings")
            continue
        for platform, state in validation.items():
            if platform not in plats:
                errors.append(f"{where}: validation for platform not listed in platforms: {platform}")
            if state not in VALIDATIONS:
                errors.append(f"{where}: invalid validation {state!r} for {platform}")
            if state == "passed" and not str(evidence.get(platform, "")).strip():
                errors.append(f"{where}: validation 'passed' for {platform} requires evidence")
        for platform in plats:
            if not meta.get("_planned") and platform not in validation:
                errors.append(f"{where}: no validation entry for platform {platform}")
    return errors


def check_prerequisites(records, label):
    errors = []
    for lesson_id, meta in records.items():
        for prereq in _as_list(meta.get("prerequisites", [])):
            if prereq not in records:
                errors.append(f"{label(meta)}: unknown prerequisite {prereq!r}")
    # Cycle detection (depth-first).
    state = {}

    def visit(node, trail):
        if state.get(node) == "done" or node not in records:
            return
        if state.get(node) == "active":
            errors.append("Prerequisite cycle: " + " -> ".join(trail + [node]))
            return
        state[node] = "active"
        for prereq in _as_list(records[node].get("prerequisites", [])):
            visit(prereq, trail + [node])
        state[node] = "done"

    for lesson_id in records:
        visit(lesson_id, [])
    return errors


def collect(root, docs):
    """Load everything. Return (planned_config or None, lessons, planned_records, errors)."""
    config = load_planned(root)
    lessons, errors = load_lessons(root, docs)
    planned = {}
    if config:
        for entry in config.get("topic", []):
            record = dict(entry, status="planned", _planned=True)
            record.setdefault("validation", {})
            if record.get("id") in planned or record.get("id") in lessons:
                errors.append(f"curriculum/planned.toml: duplicate id {record.get('id')}")
            planned[record.get("id")] = record
    return config, lessons, planned, errors


def link_for(docs, meta):
    return meta["_path"].relative_to(docs).as_posix()


def generate_table(docs, config, lessons, planned):
    order = sorted(config["domains"])

    def sort_key(meta):
        return (order.index(meta["domain"]) if meta.get("domain") in order else 99, meta["id"])

    rows = ["| ID | Topic | Domain | Level | Status | Validation |", "| --- | --- | --- | --- | --- | --- |"]
    for meta in sorted(lessons.values(), key=sort_key):
        validation = "; ".join(f"{p}: {s}" for p, s in meta.get("validation", {}).items()) or "-"
        topic = f"[{meta['title']}]({link_for(docs, meta)})"
        rows.append(f"| `{meta['id']}` | {topic} | {meta['domain']} | {meta['difficulty']} "
                    f"| {meta['status']} | {validation} |")
    for meta in sorted(planned.values(), key=sort_key):
        rows.append(f"| `{meta['id']}` | {meta['title']} | {meta['domain']} | {meta['difficulty']} "
                    f"| planned | - |")
    return "\n".join(rows)


def replace_block(text, table):
    """Return text with the generated block replaced, or None if markers are absent."""
    if text.count(BEGIN) != 1 or text.count(END) != 1 or text.index(BEGIN) > text.index(END):
        return None
    head, rest = text.split(BEGIN)
    _, tail = rest.split(END)
    return f"{head}{BEGIN}\n{table}\n{END}{tail}"


def validate(root, docs):
    """Return a list of error strings; empty when metadata and roadmap are consistent."""
    config, lessons, planned, errors = collect(root, docs)
    if config is None and not lessons:
        return errors  # curriculum tracking not in use in this tree
    if config is None:
        return errors + ["curriculum/planned.toml is missing"]
    domains = config.get("domains", {})
    platforms = set(config.get("platforms", []))
    records = {**planned, **lessons}
    label = lambda meta: str(meta["_path"].relative_to(root)) if "_path" in meta else f"planned:{meta.get('id')}"
    errors += validate_records(records, domains, platforms, label)
    errors += check_prerequisites(records, label)
    roadmap = docs / "roadmap.md"
    if not roadmap.is_file():
        errors.append("docs/roadmap.md is missing")
    elif not errors:
        current = roadmap.read_text()
        expected = replace_block(current, generate_table(docs, config, lessons, planned))
        if expected is None:
            errors.append(f"docs/roadmap.md: missing or malformed generated-table markers ({BEGIN} ... {END})")
        elif expected != current:
            errors.append("docs/roadmap.md: generated status table is stale; run "
                          "`python scripts/host/curriculum.py roadmap --write`")
    return errors


def next_lessons(lessons, completed):
    """Implemented lessons not yet completed whose prerequisites are all completed."""
    done = set(completed)
    return [
        meta for meta in sorted(lessons.values(), key=lambda m: m["id"])
        if meta["id"] not in done and meta["status"] in ("draft", "ready", "needs-revision")
        and all(p in done for p in _as_list(meta.get("prerequisites", [])))
    ]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["check", "roadmap", "next"])
    parser.add_argument("--write", action="store_true", help="roadmap: rewrite docs/roadmap.md")
    parser.add_argument("--root", default=".")
    parser.add_argument("--progress", help="next: progress file (default progress/progress.toml, "
                        "else progress/progress.example.toml)")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    docs = root / "docs"
    if args.command == "check":
        errors = validate(root, docs)
        print("\n".join(errors) if errors else "OK: lesson metadata and roadmap table",
              file=sys.stderr if errors else sys.stdout)
        return 1 if errors else 0
    config, lessons, planned, errors = collect(root, docs)
    if errors or config is None:
        print("\n".join(errors or ["curriculum/planned.toml is missing"]), file=sys.stderr)
        return 1
    if args.command == "roadmap":
        table = generate_table(docs, config, lessons, planned)
        if not args.write:
            print(table)
            return 0
        path = docs / "roadmap.md"
        updated = replace_block(path.read_text(), table)
        if updated is None:
            print("roadmap.md has no generated-table markers", file=sys.stderr)
            return 1
        path.write_text(updated)
        return 0
    progress = Path(args.progress) if args.progress else None
    if progress is None:
        for name in ("progress.toml", "progress.example.toml"):
            if (root / "progress" / name).is_file():
                progress = root / "progress" / name
                break
    completed = tomllib.loads(progress.read_text()).get("completed", []) if progress else []
    unknown = [c for c in completed if c not in lessons]
    if unknown:
        print(f"Warning: unknown completed ids ignored: {', '.join(unknown)}", file=sys.stderr)
    print(f"Progress file: {progress or 'none (nothing completed)'}")
    candidates = next_lessons(lessons, completed)
    for meta in candidates:
        print(f"  {meta['id']:<16} {meta['title']}  [{meta['status']}]")
    if not candidates:
        print("  No lessons are currently unlocked.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
