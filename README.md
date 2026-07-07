# Help Me Grow

Help Me Grow is a Codex skill/plugin that turns local Codex and Claude Code conversations into a daily markdown growth report. The report focuses on themes, learnings, action items, and suggested practice instead of preserving a full transcript.

## What It Reads

- Codex sessions from `~/.codex/sessions/YYYY/MM/DD/*.jsonl`
- Claude Code JSONL sessions from `~/.claude/projects/**/*.jsonl`

It does not scan Claude Desktop app storage or Claude export files.

## Output

By default, reports are written to:

```bash
~/Documents/YYYY-MM-DD-help-me-grow.md
```

You can override the destination with `--output`:

```bash
python3 skills/help-me-grow/scripts/collect_daily_chats.py --date 2026-07-07 --output ./report.md
```

## Run The Collector

For today:

```bash
python3 skills/help-me-grow/scripts/collect_daily_chats.py
```

For a specific date:

```bash
python3 skills/help-me-grow/scripts/collect_daily_chats.py --date 2026-07-07
```

The collector creates a markdown draft with source notes and TODO sections. The skill instructions then guide Codex to rewrite the draft into a concise, evidence-grounded growth report.

## Repo Layout

```text
.codex-plugin/plugin.json
commands/helpmegrow.md
skills/help-me-grow/SKILL.md
skills/help-me-grow/agents/openai.yaml
skills/help-me-grow/scripts/collect_daily_chats.py
```

## Plugin Notes

This repo is structured as a Codex plugin with a bundled skill and command file. In the current local Codex CLI build tested during development, plugin/global slash commands were not indexed by the TUI, so `@Help-Me-Grow` or natural-language invocation may be more reliable than `/helpmegrow`.

## Install From GitHub

After this repo is pushed to GitHub, add its marketplace to Codex:

```bash
codex plugin marketplace add LeoYuanjieLi/help-me-grow --ref main
```

Then open the plugin browser:

```text
/plugins
```

Find `Help Me Grow` in the `help-me-grow-marketplace` source and install it.

## Development

Smoke test the collector without writing to Documents:

```bash
python3 skills/help-me-grow/scripts/collect_daily_chats.py --date 2026-07-07 --output /tmp/help-me-grow.md
```

The script uses only the Python standard library.
