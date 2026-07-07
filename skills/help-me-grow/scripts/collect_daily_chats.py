#!/usr/bin/env python3
"""Collect local Claude Code/Codex chats for one day into a markdown draft."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
from pathlib import Path
from typing import Any, Iterable


HOME = Path.home()
MAX_MESSAGE_CHARS = 2500
MAX_CONVERSATION_CHARS = 18000


def default_output_path(day: dt.date) -> Path:
    return HOME / "Documents" / f"{day.isoformat()}-help-me-grow.md"


def local_date(value: str | None) -> dt.date | None:
    if not value:
        return None
    text = value.replace("Z", "+00:00")
    try:
        parsed = dt.datetime.fromisoformat(text)
    except ValueError:
        return None
    if parsed.tzinfo:
        parsed = parsed.astimezone()
    return parsed.date()


def clean_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        text = value
    elif isinstance(value, list):
        parts = []
        for item in value:
            if isinstance(item, dict):
                parts.append(str(item.get("text") or item.get("content") or ""))
            else:
                parts.append(str(item))
        text = "\n".join(parts)
    elif isinstance(value, dict):
        text = str(value.get("text") or value.get("content") or value)
    else:
        text = str(value)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return text


def extract_codex_message(record: dict[str, Any]) -> tuple[str, str] | None:
    payload = record.get("payload") or {}
    if record.get("type") != "response_item":
        return None
    if payload.get("type") != "message":
        return None
    role = payload.get("role")
    if role not in {"user", "assistant"}:
        return None
    content = payload.get("content") or []
    chunks = []
    for item in content:
        if not isinstance(item, dict):
            continue
        if item.get("type") in {"input_text", "output_text", "text"}:
            chunks.append(clean_text(item.get("text")))
    text = clean_text("\n".join(chunks))
    if not text or text.startswith("<environment_context>") or text.startswith("<turn_aborted>"):
        return None
    return role, text


def extract_claude_message(record: dict[str, Any]) -> tuple[str, str] | None:
    message = record.get("message") if isinstance(record.get("message"), dict) else record
    role = message.get("role") or record.get("role") or message.get("sender")
    if role in {"human", "user"}:
        role = "user"
    elif role in {"assistant", "claude"}:
        role = "assistant"
    else:
        return None
    text = clean_text(message.get("content") or record.get("content") or record.get("text"))
    if not text:
        return None
    return role, text


def read_jsonl(path: Path) -> Iterable[dict[str, Any]]:
    try:
        with path.open("r", encoding="utf-8", errors="replace") as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                try:
                    yield json.loads(line)
                except json.JSONDecodeError:
                    continue
    except OSError:
        return


def title_from_messages(messages: list[tuple[str, str]]) -> str:
    for role, text in messages:
        if role == "user":
            one_line = re.sub(r"\s+", " ", text)
            return one_line[:80] + ("..." if len(one_line) > 80 else "")
    return "Untitled conversation"


def conversation_block(tool: str, path: Path, messages: list[tuple[str, str]], timestamps: list[str]) -> dict[str, Any]:
    start = min(timestamps) if timestamps else ""
    end = max(timestamps) if timestamps else ""
    return {
        "tool": tool,
        "path": str(path),
        "title": title_from_messages(messages),
        "start": start,
        "end": end,
        "messages": messages,
    }


def codex_conversations(day: dt.date) -> list[dict[str, Any]]:
    root = HOME / ".codex" / "sessions" / f"{day.year:04d}" / f"{day.month:02d}" / f"{day.day:02d}"
    conversations = []
    for path in sorted(root.glob("*.jsonl")):
        messages: list[tuple[str, str]] = []
        timestamps: list[str] = []
        for record in read_jsonl(path):
            if local_date(record.get("timestamp")) != day:
                continue
            item = extract_codex_message(record)
            if item:
                messages.append(item)
                timestamps.append(record.get("timestamp", ""))
        if messages:
            conversations.append(conversation_block("Codex", path, messages, timestamps))
    return conversations


def claude_code_conversations(day: dt.date) -> list[dict[str, Any]]:
    roots = [HOME / ".claude" / "projects"]
    conversations = []
    for root in roots:
        if not root.exists():
            continue
        for path in sorted(root.rglob("*.jsonl")):
            messages: list[tuple[str, str]] = []
            timestamps: list[str] = []
            for record in read_jsonl(path):
                stamp = record.get("timestamp") or record.get("created_at")
                if local_date(stamp) != day:
                    continue
                item = extract_claude_message(record)
                if item:
                    messages.append(item)
                    timestamps.append(stamp or "")
            if messages:
                conversations.append(conversation_block("Claude", path, messages, timestamps))
    return conversations


def clip_conversation(messages: list[tuple[str, str]]) -> str:
    parts = []
    total = 0
    for role, text in messages:
        clipped = text[:MAX_MESSAGE_CHARS]
        if len(text) > MAX_MESSAGE_CHARS:
            clipped += "\n[message clipped]"
        item = f"**{role}:**\n{clipped}"
        if total + len(item) > MAX_CONVERSATION_CHARS:
            parts.append("[conversation clipped]")
            break
        parts.append(item)
        total += len(item)
    return "\n\n".join(parts)


def write_markdown(day: dt.date, conversations: list[dict[str, Any]], output: Path, missing: list[str]) -> None:
    lines = [
        f"# Help Me Grow - {day.isoformat()}",
        "",
        "## Source Notes",
    ]
    if conversations:
        lines.append(f"- Collected {len(conversations)} conversation(s).")
    else:
        lines.append("- No local conversations were found for this date.")
    for note in missing:
        lines.append(f"- {note}")
    lines.extend(
        [
            "",
            "## Daily Themes",
            "- TODO: Synthesize recurring topics, skills, and decisions across today's conversations.",
            "",
            "## Conversations",
        ]
    )
    for index, conv in enumerate(conversations, start=1):
        time_range = conv["start"] if conv["start"] == conv["end"] else f"{conv['start']} - {conv['end']}"
        lines.extend(
            [
                "",
                f"### {index}. {conv['tool']}: {conv['title']}",
                f"Source: `{conv['path']}`",
                f"Time: {time_range or 'unknown'}",
                "",
                "Summary:",
                "- TODO: Summarize the purpose and outcome of this conversation.",
                "",
                "Learnings:",
                "- TODO: Capture transferable concepts, commands, design choices, or reasoning patterns.",
                "",
                "Action Items:",
                "- [ ] TODO: Add one concrete next step.",
                "",
                "Growth Notes:",
                "- TODO: Note what the user is practicing or should reinforce.",
                "",
                "<details>",
                "<summary>Source excerpts</summary>",
                "",
                clip_conversation(conv["messages"]),
                "",
                "</details>",
            ]
        )
    lines.extend(
        [
            "",
            "## Cross-Conversation Patterns",
            "- TODO: Identify patterns in questions, blockers, decisions, and skill development.",
            "",
            "## Suggested Next Practice",
            "- [ ] TODO: Choose one focused practice task for tomorrow.",
            "",
        ]
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", default=dt.date.today().isoformat(), help="Local date, YYYY-MM-DD")
    parser.add_argument("--output", help="Markdown report path")
    parser.add_argument("--raw-output", help="Alias for --output for compatibility")
    args = parser.parse_args()

    day = dt.date.fromisoformat(args.date)
    output = Path(args.output or args.raw_output or default_output_path(day)).expanduser()
    conversations = []
    conversations.extend(codex_conversations(day))
    claude_code = claude_code_conversations(day)
    conversations.extend(claude_code)

    missing = []
    if not claude_code:
        missing.append("No Claude Code JSONL sessions were found for this date.")
    if not any(conv["tool"] == "Codex" for conv in conversations):
        missing.append("No Codex JSONL sessions were found for this date.")

    write_markdown(day, conversations, output, missing)
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
