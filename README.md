# Alarm Clock CLI

A small **Python CLI alarm clock** — no web UI, no database. Set alarms from the terminal, run a foreground scheduler, and get alerted when they fire.

Built as a take-home exercise focused on **problem definition, engineering tradeoffs, and validation** — not feature count.

## Quick start

```bash
cd alarm-clock-cli
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# Set an alarm 1–2 minutes from now (use your local time)
python -m alarm_clock add 07:30 --label "Wake up"
python -m alarm_clock add 18:00 --days mon tue wed thu fri --label "Standup"
python -m alarm_clock list

# Run the scheduler (leave this terminal open)
python -m alarm_clock run
```

Or after install: `alarm-clock add 07:30 --label "Wake up"`

**Storage:** alarms saved to `~/.alarm-clock/alarms.json` (override with `--store /path/to/file.json`).

## Commands

| Command | Description |
|---------|-------------|
| `add HH:MM [--label TEXT] [--days mon tue ...] [--once]` | Create alarm |
| `list` | Show all alarms |
| `remove ID` | Delete alarm |
| `enable ID` / `disable ID` | Toggle alarm |
| `run` | Foreground scheduler — rings at alarm time |

## Design decisions (summary)

See [AI_USAGE.md](./AI_USAGE.md) for how AI was used to refine requirements and the full decision log.

| Decision | Choice | Why |
|----------|--------|-----|
| Persistence | JSON file | Meets “no database”; simple to inspect and test |
| Scheduler | Foreground `run` loop | Honest CLI tool — no background daemon complexity in 2–3 hrs |
| Repeat | Optional weekdays | Covers daily + work-week without cron |
| One-shot | `--once` flag | Meeting reminders vs recurring wake alarms |
| Alert | Terminal bell + macOS `afplay` | Works headless; audible on Mac without extra deps |

## Test

```bash
pip install -e ".[dev]"
pytest -q
```

## Submission checklist (BTR Group)

Email **akanksha@btr.group** within 24 hours:

1. **GitHub repo** (this project + README)
2. **Screen recording** with narration of your build process
3. **CV**

**Subject:** `Senior Software Engineer- Pankaj Verma`

## Demo script for screen recording (~5 min)

1. Show README + AI_USAGE.md — how you defined the problem with AI
2. Run `pytest -q` — show tests pass
3. `alarm-clock add` for a time 1–2 minutes ahead
4. `alarm-clock list`
5. `alarm-clock run` — wait for alarm, show sound + message
6. Show `~/.alarm-clock/alarms.json`
