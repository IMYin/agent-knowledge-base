#!/usr/bin/env python3
"""
Standalone repository linter for Agent Knowledge Base.

Verifies:
  1. Required root documents exist (`README.md`, `PLAYBOOK.md`, `CONTRIBUTING.md`, `LICENSE`).
  2. `PLAYBOOK.md` stays compact (<= 200 lines).
  3. All Markdown files in `guides/`, `patterns/`, and `repos/` have valid YAML frontmatter
     with required keys (`title`, `summary`, plus `repo` and `commit` for `repos/`).
  4. All relative Markdown links resolve to existing files in the repository.
  5. No concrete local workstation paths are leaked in Markdown files.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REQUIRED_ROOT_FILES = ("README.md", "PLAYBOOK.md", "CONTRIBUTING.md", "LICENSE")
CONTENT_DIRS = ("guides", "patterns", "repos")

MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
LOCAL_VOLUME_RE = re.compile(r"/Volumes/[A-Za-z0-9._-]+/")
LOCAL_HOME_RE = re.compile(r"/(?:Users|home)/([A-Za-z0-9._-]+)/")
ALLOWED_HOME_EXAMPLES = {"...", "example", "user", "alice", "bob", "fini"}


def parse_frontmatter(text: str) -> tuple[dict[str, str] | None, str | None]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, "missing opening '---' YAML frontmatter delimiter"

    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return None, "missing closing '---' YAML frontmatter delimiter"

    fields: dict[str, str] = {}
    for raw in lines[1:end_idx]:
        if not raw.strip() or raw.lstrip().startswith(("#", "-")):
            continue
        m = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", raw)
        if m:
            key = m.group(1)
            val = m.group(2).strip().strip("\"'")
            fields[key] = val
    return fields, None


def iter_markdown_files() -> list[Path]:
    files: list[Path] = []
    for p in sorted(ROOT.rglob("*.md")):
        if any(part.startswith(".") for part in p.relative_to(ROOT).parts):
            continue
        files.append(p)
    return files


def check_links(md_path: Path, errors: list[str]) -> int:
    rel = md_path.relative_to(ROOT)
    text = md_path.read_text(encoding="utf-8")
    in_fence = False
    links_checked = 0

    for lineno, line in enumerate(text.splitlines(), 1):
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue

        for m in MD_LINK_RE.finditer(line):
            raw_target = m.group(1).strip()
            if not raw_target:
                continue
            target = raw_target.split("#", 1)[0].split("?", 1)[0].strip()
            if not target or target.startswith("#"):
                continue
            if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target):
                continue

            links_checked += 1
            resolved = (md_path.parent / target).resolve()
            try:
                resolved.relative_to(ROOT)
            except ValueError:
                errors.append(f"{rel}:{lineno}: relative link escapes repository root: {raw_target}")
                continue
            if not resolved.exists():
                errors.append(f"{rel}:{lineno}: broken relative link: {raw_target}")

    return links_checked


def check_local_paths(md_path: Path, errors: list[str]) -> None:
    rel = md_path.relative_to(ROOT)
    text = md_path.read_text(encoding="utf-8")
    for lineno, line in enumerate(text.splitlines(), 1):
        if LOCAL_VOLUME_RE.search(line):
            errors.append(f"{rel}:{lineno}: leaked local volume path")
        for m in LOCAL_HOME_RE.finditer(line):
            if m.group(1) not in ALLOWED_HOME_EXAMPLES:
                errors.append(f"{rel}:{lineno}: leaked local home path ({m.group(0)})")


def main() -> int:
    errors: list[str] = []

    for req in REQUIRED_ROOT_FILES:
        if not (ROOT / req).is_file():
            errors.append(f"missing required root file: {req}")

    playbook = ROOT / "PLAYBOOK.md"
    if playbook.is_file():
        pb_lines = playbook.read_text(encoding="utf-8").splitlines()
        if len(pb_lines) > 200:
            errors.append(f"PLAYBOOK.md: exceeds 200-line compactness limit ({len(pb_lines)} lines)")

    counts = {d: 0 for d in CONTENT_DIRS}
    for folder in CONTENT_DIRS:
        dir_path = ROOT / folder
        if not dir_path.is_dir():
            errors.append(f"missing required content directory: {folder}/")
            continue
        for md in sorted(dir_path.glob("*.md")):
            counts[folder] += 1
            rel = md.relative_to(ROOT)
            fields, fm_err = parse_frontmatter(md.read_text(encoding="utf-8"))
            if fm_err or fields is None:
                errors.append(f"{rel}: {fm_err}")
                continue
            required_keys = ["title", "summary"]
            if folder == "repos":
                required_keys.extend(["repo", "commit"])
            for k in required_keys:
                if not fields.get(k):
                    errors.append(f"{rel}: missing or empty frontmatter field '{k}'")

    total_links = 0
    for md in iter_markdown_files():
        total_links += check_links(md, errors)
        check_local_paths(md, errors)

    if errors:
        print(f"KB LINT FAILED ({len(errors)} error(s)):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(
        f"OK: {counts['guides']} guides, {counts['patterns']} patterns, "
        f"{counts['repos']} repo audits, {total_links} relative links verified (0 errors)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
