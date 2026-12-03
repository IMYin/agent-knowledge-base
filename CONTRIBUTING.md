# Contributing to Agent Knowledge Base

Contributions that improve existing audits, add new source-verified repository notes, or distill cross-repository architectural patterns are welcome.

## Quality Standards

Every technical claim in this repository must be grounded in actual source inspection:

1. **No README paraphrasing**: Repository notes under `repos/` must inspect entry points, core pipelines, state machines, schemas, error handling, telemetry, and license boundaries.
2. **Pin exact commits and line ranges**: Anchor every repository audit to `owner/repo@<short-sha>` and cite code paths with line numbers (`path/to/file.ext#L10-L42`).
3. **Report limitations honestly**: Document real bugs, licensing risks (e.g., AGPL-3.0, PolyForm Noncommercial, Source-Available), silent network telemetry, and environment assumptions alongside strengths.
4. **Never commit secrets or machine-specific paths**: Use placeholders (e.g., `/path/to/workspace`) instead of personal local directories.

## Directory & Naming Conventions

- `PLAYBOOK.md` — Compact Tier-1 quick-reference pointers (`<= 200` lines).
- `guides/<topic-slug>.md` — Domain entry guides connecting engineering problems, rules of thumb, and audited repos.
- `patterns/<pattern-slug>.md` — Cross-repository design patterns, minimal implementation skeletons, and anti-patterns.
- `repos/<owner>__<repo>.md` — Source-level repository audits (double underscore separating GitHub owner and repo name).

## Required YAML Frontmatter

All Markdown files inside `guides/`, `patterns/`, and `repos/` must begin with YAML frontmatter containing:

- `title`: Document title (for `repos/`, use `"owner/repo"`).
- `date`: Audit or update date (`YYYY-MM-DD`).
- `summary`: Concise technical summary.
- `domain` & `tags`: Classification metadata.
- For `repos/*.md`, also include:
  - `repo`: `"owner/repo"`
  - `commit`: Short Git SHA of the audited revision.

## Local Verification

Run the built-in linter before opening a pull request:

```bash
python3 scripts/check-kb.py
```

Ensure all frontmatter checks, relative Markdown links, and path hygiene checks pass with exit code `0`.
