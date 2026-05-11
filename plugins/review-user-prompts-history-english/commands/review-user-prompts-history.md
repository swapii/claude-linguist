---
description: Review the user's English-mistake history across recent Claude Code sessions and produce a rule-grouped report (or learning plan).
argument-hint: "[7d|30d|all]"
---

Run the skill `review-user-prompts-history-english` to produce a rule-grouped English mistakes report from the user's actually-typed prompts in past Claude Code sessions across all projects.

Arguments: `$ARGUMENTS`

Argument handling:
- empty → default 30-day window (`--days 30`)
- a bare number or `Nd` (e.g. `7`, `7d`, `14d`) → `--days N`
- `Nw` (e.g. `2w`) → `--days (N*7)`
- `all` → `--all`
- anything else → tell the user the accepted formats and stop

Output format: inline rule-grouped report by default. If the user has separately mentioned saving to a notes vault, writing a Markdown file, or wanting a learning plan, follow that direction instead — the skill body explains all three modes.
