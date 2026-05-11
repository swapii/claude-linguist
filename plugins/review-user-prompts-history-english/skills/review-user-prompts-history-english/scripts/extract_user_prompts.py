#!/usr/bin/env python3
"""Extract real human-typed prompts from Claude Code session JSONL files.

Walks ~/.claude/projects/*/ and emits a JSON document listing every prompt the
user actually typed, with timestamp, session id, and project. Filters out
tool-result replies, hook-injected content, interrupt markers, slash-command
metadata, and local-command output that share the same `type: "user"` event
shape but are not the user's own writing.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Iterator

DEFAULT_PROJECTS_DIR = Path.home() / ".claude" / "projects"
DEFAULT_DAYS = 30

INTERRUPT_PREFIX = "[Request interrupted"

SYSTEM_TAG_PREFIXES = (
    "<command-message>",
    "<command-name>",
    "<local-command-caveat>",
    "<local-command-stdout>",
    "<local-command-stderr>",
    "<task-notification>",
)

COMMAND_ARGS_RE = re.compile(
    r"<command-args>(?P<args>.*?)</command-args>",
    re.DOTALL,
)


@dataclass(frozen=True)
class Prompt:
    session_id: str | None
    project: str
    timestamp: str
    cwd: str | None
    text: str


def extract_text(raw: str) -> str | None:
    """Given a raw `message.content` string, return the user-typed English.

    Returns None when the content is not the user's own writing (interrupt
    marker, local-command caveat, slash command with no args, empty).
    """
    raw = raw.strip()
    if not raw:
        return None
    if raw.startswith(INTERRUPT_PREFIX):
        return None
    if any(raw.startswith(tag) for tag in SYSTEM_TAG_PREFIXES):
        match = COMMAND_ARGS_RE.search(raw)
        if not match:
            return None
        args = match.group("args").strip()
        return args or None
    return raw


def parse_session(path: Path, since: datetime | None) -> Iterator[Prompt]:
    try:
        fp = path.open(encoding="utf-8")
    except OSError as exc:
        print(f"warning: skipping {path}: {exc}", file=sys.stderr)
        return
    with fp:
        for line in fp:
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            if obj.get("type") != "user":
                continue
            if obj.get("isMeta"):
                continue
            if obj.get("isSidechain"):
                continue
            if "toolUseResult" in obj:
                continue
            if "sourceToolUseID" in obj:
                continue
            message = obj.get("message") or {}
            content = message.get("content")
            if not isinstance(content, str):
                continue
            ts_str = obj.get("timestamp")
            if not ts_str:
                continue
            try:
                ts = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
            except ValueError:
                continue
            if since and ts < since:
                continue
            text = extract_text(content)
            if not text:
                continue
            yield Prompt(
                session_id=obj.get("sessionId"),
                project=path.parent.name,
                timestamp=ts.isoformat(),
                cwd=obj.get("cwd"),
                text=text,
            )


def collect_prompts(
    projects_dir: Path, since: datetime | None
) -> list[Prompt]:
    prompts: list[Prompt] = []
    for project_dir in sorted(projects_dir.iterdir()):
        if not project_dir.is_dir():
            continue
        for session_file in sorted(project_dir.glob("*.jsonl")):
            if since:
                mtime = datetime.fromtimestamp(
                    session_file.stat().st_mtime, tz=timezone.utc
                )
                if mtime < since:
                    continue
            prompts.extend(parse_session(session_file, since))
    prompts.sort(key=lambda p: p.timestamp)
    return prompts


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    window = parser.add_mutually_exclusive_group()
    window.add_argument(
        "--days",
        type=int,
        default=DEFAULT_DAYS,
        help=f"only include messages from the last N days (default: {DEFAULT_DAYS})",
    )
    window.add_argument(
        "--all",
        action="store_true",
        help="include all messages, ignoring --days",
    )
    parser.add_argument(
        "--projects-dir",
        type=Path,
        default=DEFAULT_PROJECTS_DIR,
        help=f"path to Claude Code projects dir (default: {DEFAULT_PROJECTS_DIR})",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="write JSON to this path instead of stdout",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if not args.projects_dir.exists():
        print(f"error: {args.projects_dir} not found", file=sys.stderr)
        return 1

    since: datetime | None = None
    if not args.all:
        since = datetime.now(timezone.utc) - timedelta(days=args.days)

    prompts = collect_prompts(args.projects_dir, since)

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "since": since.isoformat() if since else None,
        "count": len(prompts),
        "prompts": [p.__dict__ for p in prompts],
    }
    rendered = json.dumps(payload, indent=2, ensure_ascii=False)

    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
        print(
            f"wrote {len(prompts)} prompts to {args.output}",
            file=sys.stderr,
        )
    else:
        print(rendered)
    return 0


if __name__ == "__main__":
    sys.exit(main())
