# AI Usage

This take-home asked us to **use AI before coding** to refine requirements, design, and plan — and to show that thinking. Below is what I did.

## Tool

- **Cursor (Claude)** — requirements brainstorming, scaffolding, tests, and docs
- **pytest** — validation

## Step 1 — Refine requirements (before coding)

I pasted the brief into AI and asked: *“What’s in scope for a CLI alarm clock in 2–3 hours? What should I explicitly not build?”*

**Kept in scope (MVP):**

- Set alarm at `HH:MM` with optional label
- List / remove / enable / disable
- Foreground `run` command that triggers at the right minute
- Persist alarms across restarts (JSON file — not a database)
- Tests for time logic and storage

**Cut ( consciously ):**

- Web UI, React, database (per spec)
- Background OS daemon / launchd (too much ops for the time box)
- Snooze UI (needs interactive TTY handling — deferred)
- Time zones (local machine time only — documented)
- Multiple sound packs / plugins

## Step 2 — Design (with AI, edited by me)

AI suggested a layered layout; I kept it minimal:

```
cli.py        → argparse commands
models.py     → Alarm + should_fire logic
storage.py    → JSON read/write
scheduler.py  → run loop + list formatting
audio.py      → bell / afplay
```

**Key tradeoff:** foreground scheduler vs background service. I chose **foreground `run`** because it’s easy to demo in a screen recording, easy to stop (Ctrl+C), and matches “CLI application” without hidden processes.

## Step 3 — Where AI helped

- Drafting argparse subcommands and help text
- `should_fire` edge cases (same minute twice, weekday filter)
- pytest cases for storage round-trip and CLI smoke test
- README structure and this document

## Step 4 — What I changed or rejected from AI

| AI suggestion | My decision |
|---------------|-------------|
| Use SQLite | Rejected — spec says no database; JSON is enough |
| `schedule` library dependency | Rejected — stdlib loop is clearer for a tiny app |
| Snooze with threaded input | Rejected for MVP — scope creep |
| Dataclass + UUID ids | Kept — simple and testable |
| Rich/Typer for pretty CLI | Rejected — argparse is stdlib-only at runtime |

## Example prompts

1. *“Given no spec, what’s a reasonable MVP CLI alarm clock in 2–3 hours?”*
2. *“Design should_fire so an alarm doesn’t ring twice in the same minute.”*
3. *“Write pytest tests for JSON storage and time parsing without a real sleep loop.”*

## How I verified correctness

```bash
pip install -e ".[dev]"
pytest -q
```

Manual check:

```bash
python -m alarm_clock add $(date -v+1M +%H:%M) --label "Test" --once
python -m alarm_clock run
```

## What I would do with more time

- Snooze (`s` + minutes) with non-blocking input
- `--test` flag to fire immediately for demos
- launchd/systemd unit example for always-on use
- Timezone-aware alarms

## Summary

AI helped me **narrow the problem**, **draft structure**, and **speed up tests/docs**. I owned the tradeoffs (JSON, foreground run, no snooze in v1) and validated with pytest + a live run.
