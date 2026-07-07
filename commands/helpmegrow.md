---
description: Collect today's Claude Code and Codex chats and write a markdown growth report with learnings and action items.
---

# Help Me Grow

Create a markdown report that helps the user grow from today's AI conversations.

## Preflight

1. Use the `help-me-grow` skill bundled in this plugin.
2. Determine the target date:
   - Use today's local date unless the user supplied a specific `YYYY-MM-DD`.
3. Choose the output path:
   - Default to `~/Documents/YYYY-MM-DD-help-me-grow.md`.
   - Use the user's requested path when provided, passing it with `--output`.

## Plan

1. Run the collector script from the bundled skill.
2. Read the generated markdown draft.
3. Rewrite the TODO sections into a concise growth-oriented report.
4. Preserve source file paths and source notes.

## Commands

Run:

```bash
python3 skills/help-me-grow/scripts/collect_daily_chats.py --date YYYY-MM-DD
```

Replace `YYYY-MM-DD` with the target local date. Add `--output <path>` when the user requests a specific destination.

## Verification

1. Confirm the output markdown file exists.
2. Confirm it includes:
   - Daily Themes
   - Conversations
   - Learnings
   - Action Items
   - Cross-Conversation Patterns
   - Suggested Next Practice
3. Mention any missing source family, such as no Claude Code logs found.

## Summary

Return the final markdown file path and a short note about how many conversations were summarized.
