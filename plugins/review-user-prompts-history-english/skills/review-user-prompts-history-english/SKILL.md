---
name: review-user-prompts-history-english
description: Produces a rule-grouped English mistakes report from the user's past Claude Code prompts across all projects, by re-reviewing every prompt the user actually typed in recent sessions and aggregating the findings by underlying grammar rule. Use whenever the user runs `/review-user-prompts-history-english:review-user-prompts-history`, asks for "my recent English mistakes", "what English errors do I keep making", "a summary of my prompts' grammar", "what should I study to improve my English", or asks for a personalized English learning plan based on their writing history. Also use when the user wants this report saved into a notes vault (Obsidian, etc.).
---

# Review user prompts history (English)

Aggregate English mistakes across the user's actually-typed Claude Code prompts and produce a rule-grouped report. The user gets a personalized, evidence-based view of which English rules they break most often — using their own past writing as the source material, not synthetic examples.

This complements the sibling skill `review-user-prompt-english`, which reviews one message at a time as the user writes it. This skill reviews many messages at once and looks for *patterns*.

## Workflow

1. Run the bundled parser script to extract real user-typed prompts from JSONL session files under `~/.claude/projects/`. The script handles all the noisy filtering — tool-result replies, hook-injected content, slash-command metadata, interrupt markers, local-command output, task notifications.
2. Read the JSON the parser emits.
3. Re-review every prompt against the same rules as `review-user-prompt-english` (see "Review rules" below).
4. Aggregate findings by *rule*, not by phrase.
5. Decide the output format from context (see "Output format") and produce it.

## Running the parser

The parser lives at `scripts/extract_user_prompts.py` next to this file. From inside Claude Code:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/review-user-prompts-history-english/scripts/extract_user_prompts.py" --days 30 --output /tmp/prompts.json
```

Arguments:
- `--days N` — only include messages from the last N days (default: 30).
- `--all` — ignore the time window, include every session.
- `--output PATH` — write JSON to a file. Default: stdout. Prefer `--output` for large windows so the output doesn't clog your context.

If the slash command passes an argument (e.g. `7d`, `14`, `all`), translate it:
- `7d`, `7`, `7 days` → `--days 7`
- `2w`, `14d` → `--days 14`
- `all` → `--all`
- empty → default 30 days

The script outputs JSON of the form:

```json
{
  "generated_at": "2026-05-11T...",
  "since": "2026-04-11T...",
  "count": 559,
  "prompts": [
    {
      "session_id": "...",
      "project": "-Users-pavel-Projects-foo",
      "timestamp": "2026-04-27T19:14:18.590000+00:00",
      "cwd": "/Users/pavel/Projects/foo",
      "text": "I don't know what is the problem with informations we receive from backend."
    }
  ]
}
```

For large windows you don't need to load every prompt into context — read the JSON in chunks if needed, or write a short Python one-liner to pre-filter (e.g. drop Russian-only or very-short prompts before reviewing).

## What counts as the user's writing

The parser already filters most non-user content. A few extra things to ignore *while reviewing*, because the parser keeps them but they aren't English the user is trying to write well:

- **Non-English prompts** (Russian, Spanish, etc.). The user is practicing English — leave other languages alone. You can detect with a quick check for Cyrillic/other scripts.
- **Pasted code, logs, error messages, file paths, identifiers** inside English prompts. Review the prose around them, not the code itself. The same nuance as the per-message skill.
- **Very short prompts** like "yes", "ok", "do it", "push". Nothing to review unless there is a clear mistake.
- **Quoted text** ("the docs say X") — that's someone else's writing.

## Review rules

Apply the same rules as `review-user-prompt-english`. Scan for grammar, spelling, punctuation, articles, prepositions, tense, subject-verb agreement, word choice, awkward phrasing. Threshold: what would be wrong in a semi-formal email to a colleague; ignore chat-speak (lowercase starts, intentional fragments, no greeting).

Prioritize structural mistakes — question form, tense with since/for, embedded question order, subject-verb agreement, article omission, prepositions, uncountable nouns. Surface mistakes (typos, capitalization) come last.

## Aggregating findings

The aggregation is **rule-centric**, not phrase-centric. Two mistakes go under the same rule if and only if the explanation a learner needs is the same.

For each rule group, collect:
- The rule name (short, learner-meaningful — e.g. `Article with countable nouns`, `Subject-verb agreement`, `Preposition with "depend"`).
- A one-line explanation of the rule.
- Total times the rule was broken across all reviewed prompts.
- 2–3 representative diffs picked from different prompts — choose the cleanest, most pedagogically useful examples (a short fragment that isolates the mistake).
- Optional: the date and project of each example, so the user knows roughly when they made the mistake.

Order rule groups by total broken count, most common first. The learner reads the highest-value corrections first.

### When one rule dominates

If a single rule accounts for more than ~50% of all mistakes (this happens with article omission for Slavic-language speakers, for example), the count alone won't help the user — they already know they drop articles. Split that rule into 2–3 pedagogically meaningful sub-rules along an axis that actually changes how the user should think, e.g.:

- `Article "a/an" with first-mention countable nouns` vs.
- `Article "the" with specific/identifiable nouns` vs.
- `Article with established named things (the main branch, the build pipeline)`

Each sub-rule should have its own short explanation and its own diffs. The split is for learning value, not bookkeeping — pick axes that change the rule the user should apply.

### Diff scope

Each diff isolates exactly **one** rule. If the original fragment contains a second, unrelated mistake, leave that second mistake in place inside the diff — it will appear under its own rule's group elsewhere in the report. Fixing two rules in one diff confuses the learner about which correction belongs to which rule.

## Output format

Pick from context. Do not ask — read what the user said.

### Default: inline rule-grouped report

When the user just runs the slash command, or asks for "a report" / "show me my mistakes", produce an inline block framed by `─` (U+2500) rules with ` History review ` centered:

````
───────── History review ─────────

559 prompts reviewed, 2026-04-11 → 2026-05-11

#### Article with countable nouns (broken 12 times)

_a specific, identifiable noun usually needs **"the"** or **"a"**_
```diff
- create labels group for services
+ create a labels group for services
```
_2026-04-25 — Hypomnemata_

```diff
- merge it to main branch only after testing
+ merge it to the main branch only after testing
```
_2026-05-11 — claude-linguist_

#### Subject-verb agreement (broken 7 times)

_a singular subject in third person takes the **-s** form on the verb_
```diff
- a skill that discover sessions
+ a skill that discovers sessions
```
_2026-05-11 — claude-linguist_

... (more rule groups, ordered by frequency)

──────────────────────────────────
````

Top-of-block header: `<count> prompts reviewed, <since-date> → <today>`.

Inside each diff block: keep both lines flush-left, exactly two lines, smallest fragment that isolates the mistake.

Italics use `_..._` and bold uses `**...**` (not `*...*` — markdown flanking can break around punctuation).

### Save to a Markdown file

When the user mentions Obsidian, a notes vault, or asks to save the report — write a Markdown file. Same content as the inline format minus the `─` frame, plus a proper `# Heading` and frontmatter if the user uses Obsidian properties. Suggested filename: `english-review-history-YYYY-MM-DD.md`. Ask the user once where to save it if their preferred location isn't obvious from context, then remember it for the rest of the conversation.

### Learning plan

When the user asks "what should I study", "make me a learning plan", or "what English do I most need to improve" — turn the aggregated findings into a study plan rather than a flat report. Suggested shape:

1. Lead with a one-sentence summary of the biggest pattern.
2. Pick the top 3–5 rules by frequency.
3. For each rule: short explanation → 1–2 examples drawn from the user's *own* messages (so it's personalized) → a concrete drill or pattern to practice (e.g. "rewrite these five sentences with the correct article", or "every time you write 'depend', pair it mentally with 'on'").
4. End with a small set of next-step suggestions (e.g. "review this plan again in a month with the same command and see whether the top rules have shifted").

Order strictly by impact — fixing the top rule should help most.

## Edge cases

- **No prompts in window**: tell the user, suggest widening (`--all` or a bigger `--days`). No review block.
- **No mistakes found**: a one-line positive note, no review block. (Genuinely rare — most natural English has at least one structural slip in 500+ prompts.)
- **One mistake per rule**: still group, count shows `(broken 1 time)`.
- **Mostly non-English prompts in window**: count the English ones reviewed in the header (e.g. `429 English prompts reviewed (130 skipped as non-English)`).
- **Sample is huge** (thousands of prompts): you don't need to surface every individual mistake. Cap at the top ~10 rule groups by frequency; mention the long tail in a footer line.

## What to skip

- Don't echo every prompt back to the user. The diffs in the report are enough.
- Don't list mistakes phrase-by-phrase. The whole point is the rule-level pattern.
- Don't propose stylistic rewrites or unsolicited tone polish. Only flag what the per-message skill would flag.
- Don't claim the user "always" does X based on a single example. Use the count to calibrate language ("you broke this rule N times").
