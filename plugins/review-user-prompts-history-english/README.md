# review-user-prompts-history-english

A Claude Code plugin that scans the user's past Claude Code sessions across every project, re-reviews each actually-typed prompt for English mistakes, and aggregates the findings into a rule-grouped report — so the user sees *patterns*, not isolated corrections.

Sibling plugin to [`review-user-prompt-english`](../review-user-prompt-english), which reviews one message at a time as the user writes it. This one reviews many messages at once.

Designed for non-native English speakers who want to know which grammar rules they break most often, with evidence drawn from their own writing.



## What it does

When invoked, the plugin walks every JSONL session file under `~/.claude/projects/*/`, filters out non-user content (tool replies, hook injections, slash-command metadata, interrupt markers, local-command stdout, task notifications), and emits a clean list of prompts the user actually typed. The skill then re-reviews each prompt using the same rules as `review-user-prompt-english`, groups every mistake by underlying grammatical rule, sorts the groups by frequency, and produces one of three outputs depending on what the user asked for.

The default is an inline rule-grouped report:

````
───────── History review ─────────

559 prompts reviewed, 2026-04-11 → 2026-05-11

#### Article with countable nouns (broken 12 times)

_a specific, identifiable noun usually needs **"the"** or **"a"**_
```diff
- merge it to main branch only after testing
+ merge it to the main branch only after testing
```
_2026-05-11 — claude-linguist_

```diff
- create labels group for services
+ create a labels group for services
```
_2026-04-25 — Hypomnemata_

#### Subject-verb agreement (broken 7 times)
... (more rule groups, ordered by frequency)

──────────────────────────────────
````

The skill also knows how to save the report to a Markdown file (for an Obsidian vault or any other notes setup) and how to turn the aggregated findings into a personalized English learning plan with drills tied to the user's actual mistakes — pick whichever output you want by saying so in the same message as the slash command, or in any follow-up.



## How it works

The plugin bundles three pieces.

A Python script at `skills/review-user-prompts-history-english/scripts/extract_user_prompts.py` does the JSONL parsing — it walks `~/.claude/projects/*/`, filters sessions by date, and emits a structured JSON list of user-typed prompts. The script is deterministic, fast, and runs locally with no network or LLM dependency. Date filtering uses both the session file's mtime (for fast skip) and each event's stored timestamp (for accuracy at the message level).

A skill at `skills/review-user-prompts-history-english/SKILL.md` holds the review logic — review rules, what to skip, aggregation by rule, output formats, edge cases. The skill calls the script, reads the JSON, applies the per-message review, and produces the report.

A slash command at `commands/review-user-prompts-history.md` is the user-facing entry point — `/review-user-prompts-history-english:review-user-prompts-history`. It accepts an optional argument (`7d`, `30d`, `all`) to control the time window and triggers the skill to produce the report.



## Installation

```
/plugin install review-user-prompts-history-english@claude-linguist
```

Once installed, run:

```
/review-user-prompts-history-english:review-user-prompts-history
```

or, with a custom window:

```
/review-user-prompts-history-english:review-user-prompts-history 7d
/review-user-prompts-history-english:review-user-prompts-history all
```

You can also trigger the skill via natural language — "show me my English mistakes from the last month", "what should I study to improve my English based on my prompts", "save my English review history into my notes vault".
