---
name: help-me-grow
description: "Collect and summarize the user's Claude Code and Codex conversations from a target day into a markdown growth report. Use when the user invokes /helpmegrow, asks for today's chat learnings, wants a daily Claude Code/Codex review, or wants action items and skill-building takeaways from AI coding conversations."
---

# Help Me Grow

Create a daily markdown report from local Claude Code and Codex conversations. The report should help the user grow: identify topics, decisions, technical lessons, thinking patterns, gaps, and concrete follow-up actions from each conversation.

## Workflow

1. Run the collector:

```bash
python3 skills/help-me-grow/scripts/collect_daily_chats.py
```

Use `--date YYYY-MM-DD` for a non-current day, `--output <path>` for a custom markdown path, and `--raw-output <path>` to save the raw source bundle separately.

By default, the collector writes to `~/Documents/YYYY-MM-DD-help-me-grow.md`. If the user specifies a destination, pass it with `--output <path>` and write the final report there.

2. Read the generated draft markdown.

3. Replace the draft conversation sections with concise, evidence-grounded summaries. Keep the output as markdown and preserve source file references.

4. Write the final report to the same markdown file unless the user requested another path. If they requested another path, use that path explicitly.

5. Tell the user the final markdown file path and mention any source families that were not found.

## Report Shape

Use this structure:

```markdown
# Help Me Grow - YYYY-MM-DD

## Daily Themes
- ...

## Conversations

### 1. <tool>: <short title>
Source: `<path>`
Time: <start-end if known>

Summary:
- ...

Learnings:
- ...

Action Items:
- [ ] ...

Growth Notes:
- ...

## Cross-Conversation Patterns
- ...

## Suggested Next Practice
- [ ] ...
```

## Summary Rules

- Focus on learning value, not a full transcript recap.
- Separate confirmed facts from inference. Use phrases like "Likely" or "The conversation suggests" when inferring.
- Prefer actionable, small next steps over vague advice.
- Keep each conversation to 3-7 bullets unless it was especially deep.
- Do not include secrets, tokens, credentials, or long verbatim transcript excerpts.
- If a conversation is mostly setup, debugging, or tooling, summarize the transferable lesson: workflow, diagnostic method, command pattern, design tradeoff, or habit to keep.
- If the source bundle is too large, summarize per source file first, then synthesize cross-conversation themes.

## Sources

The collector looks for:

- Codex JSONL sessions in `~/.codex/sessions/YYYY/MM/DD/`.
- Claude Code JSONL sessions in `~/.claude/projects/` when present.

Do not scan Claude Desktop app storage or exported Claude web/Desktop files. If no Claude Code chats are found, say that clearly in the report's source note instead of treating it as an error.
