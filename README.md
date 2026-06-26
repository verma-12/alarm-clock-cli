# Alarm Clock CLI

**Take-home:** Python CLI alarm clock — no web UI, no database.

This submission prioritizes **how the problem was defined, how AI was directed, and how the result was validated** — not feature count.

| Document | Purpose |
|----------|---------|
| [DESIGN.md](./DESIGN.md) | Requirements + architecture **before coding** |
| [AI_USAGE.md](./AI_USAGE.md) | Precise AI workflow — what I asked, kept, and rejected |

## Quick start

```bash
git clone https://github.com/verma-12/alarm-clock-cli.git
cd alarm-clock-cli
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# Verify alert path in 5 seconds (good for demo)
python -m alarm_clock demo --seconds 5 --label "Test alarm"

# Normal usage
python -m alarm_clock add 07:30 --label "Wake up"
python -m alarm_clock add 18:00 --days mon tue wed thu fri --label "Standup"
python -m alarm_clock list
python -m alarm_clock run          # leave terminal open; Ctrl+C to stop
```

**Storage:** `~/.alarm-clock/alarms.json` (override with `--store path.json` for tests)

## Commands

| Command | Description |
|---------|-------------|
| `add HH:MM [--label] [--days mon ...] [--once]` | Create alarm |
| `list` | Show alarms |
| `remove ID` | Delete alarm |
| `enable ID` / `disable ID` | Toggle |
| `run` | Foreground scheduler |
| `demo [--seconds 5] [--label]` | Ring once after N seconds — validates alert without waiting for clock time |

## Key decisions

| Decision | Choice | Why |
|----------|--------|-----|
| Persistence | JSON file | Spec: no database; easy to inspect |
| Scheduler | Foreground `run` | Honest CLI; demo-friendly; no daemon setup |
| Dependencies | stdlib only (runtime) | Small, readable, no install friction |
| Tests | `should_fire` + storage + CLI smoke | Tests highest-risk logic, not argparse strings |
| `demo` | 5-second test ring | Proves end-to-end without waiting until 07:30 |

## Test

```bash
pytest -q
```

## Submit to BTR Group

Email **akanksha@btr.group** within 24 hours:

1. GitHub: https://github.com/verma-12/alarm-clock-cli  
2. Screen recording (narrated process — see below)  
3. CV  

**Subject:** `Senior Software Engineer- Pankaj Verma`

## Screen recording script (~5 min)

1. **DESIGN.md** — “Here’s how I scoped MVP before coding”  
2. **AI_USAGE.md** — “Here’s exactly what I asked AI vs what I rejected”  
3. `pytest -q`  
4. `python -m alarm_clock demo --seconds 5`  
5. `add` / `list` / show `~/.alarm-clock/alarms.json`  
6. Optional: `run` with alarm 1–2 min ahead
