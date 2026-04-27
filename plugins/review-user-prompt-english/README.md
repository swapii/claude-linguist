# review-user-prompt-english

A Claude Code plugin that automatically reviews every user message for English mistakes — grammar, spelling, punctuation, articles, prepositions, tense, subject-verb agreement, and word choice — and prepends a correction block at the top of Claude's response when something is off.

Designed for non-native English speakers who want passive, low-friction practice while working with Claude on real tasks.

![Demo](skills/review-user-prompt-english/demo.gif)



## What it does

When a user message contains English mistakes, Claude prepends a rule-centric review block before the main response. 

Each grammatical rule becomes a header with a short explanation, followed by one or more `diff` fences showing every phrase in the message that breaks that rule.

Example review block:
````
───────── English review ─────────

#### Present perfect continuous with "since"

_for an action that started in the past and continues now, use **"have been + -ing"**, not the simple present_
```diff
- I'm working since Monday
+ I've been working since Monday
```

```diff
- she is studying Spanish since last year
+ she has been studying Spanish since last year
```

#### Preposition with "depend"

_the fixed collocation is **"depend on"** — never **"depend of"** or **"depend from"**_
```diff
- I depend of your answer
+ I depend on your answer
```

──────────────────────────────────
````

Then Claude continues with the main response. 

The review is **rule-centric, not phrase-centric**: repeated instances of the same mistake stack under one header as multiple diffs instead of duplicating the explanation. When a single phrase breaks several overlapping rules, a `#### Multiple issues in one phrase` group holds a whole-phrase before/after diff with one italic line per applicable rule.

The skill stays silent when the user's text is clean — no "everything looks good" messages, no visible trace that the reviewer ran. The block only appears when there's a real correction to show.



## How it works

The plugin bundles two pieces. The skill at `skills/review-user-prompt-english/SKILL.md` holds the reviewer logic — what to correct, what to ignore, the output format, and how to respond when the user asks for a deeper grammar explanation. A `UserPromptSubmit` hook at `hooks/hooks.json` fires on every user message and injects a reminder into Claude's context telling it to invoke the skill. The hook is necessary because Claude's description-based skill selection is not reliable for always-on behaviors — the hook makes invocation deterministic.




## Installation

Install this plugin into Claude Code via its marketplace mechanism (or by pointing an entry in `extraKnownMarketplaces` at this directory or git repo). 

The hook is wired up automatically on install — no manual `settings.json` editing required.

After installation, try one of the test messages in `test-messages.md` to verify the skill is triggering and rendering correctly.
