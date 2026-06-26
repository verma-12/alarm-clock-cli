# Design — Alarm Clock CLI

> Written **before implementation** to define scope, structure, and validation.  
> This is the thinking the take-home asked for — not an after-the-fact summary.

## 1. Problem statement

Build a **Python CLI alarm clock** with no detailed spec. The evaluator cares about:

- How I **define** an ambiguous problem
- How I **direct and review** AI output
- How I **validate** the result

An alarm clock, reduced to essentials, is:

> **Persist scheduled times → watch the clock → alert the user when a match occurs.**

Not a mobile app, not a web dashboard, not a distributed system.

## 2. Requirements (refined)

### Must have (MVP)

| # | Requirement | Rationale |
|---|-------------|-----------|
| R1 | Add alarm at `HH:MM` (24h) | Core user action |
| R2 | List / remove / enable / disable | Manage alarms without editing JSON by hand |
| R3 | `run` — foreground scheduler | Something must actively watch time in a CLI-only world |
| R4 | Persist across restarts | Alarms useless if lost on exit — **JSON file**, not a DB (per spec) |
| R5 | Alert user (sound + message) | “Alarm clock” implies audible/visual notice |
| R6 | Tests on time logic + storage | Highest-risk code is *when* to fire, not argparse boilerplate |

### Should have (if time permits)

| # | Feature | Rationale |
|---|---------|-----------|
| S1 | Optional label | Multiple alarms need identity |
| S2 | Weekday repeat (`--days mon fri`) | Daily vs work-week is a real use case |
| S3 | One-shot (`--once`) | Meeting reminder vs recurring wake alarm |
| S4 | `demo` command | Prove alert path in seconds (screen recording / manual QA) |

### Explicitly out of scope

- Web UI, React, database (spec)
- Background OS daemon / launchd / systemd unit
- Snooze with interactive TTY (scope + complexity)
- Time zones (local machine time only — document limitation)
- Third-party runtime deps (stdlib + pytest dev only)

## 3. Architecture

```
┌─────────────┐     ┌──────────────┐     ┌─────────────────┐
│  cli.py     │────▶│ AlarmStore   │────▶│ ~/.alarm-clock/ │
│  (argparse) │     │ (JSON file)  │     │  alarms.json    │
└──────┬──────┘     └──────────────┘     └─────────────────┘
       │
       ▼
┌─────────────┐     ┌──────────────┐
│ scheduler   │────▶│ audio.py     │
│ run loop    │     │ bell/afplay  │
└─────────────┘     └──────────────┘
       ▲
       │
┌─────────────┐
│ models.py   │  ← should_fire() — pure logic, easy to unit test
└─────────────┘
```

**Why foreground `run`?**  
A CLI alarm needs a living process to watch time. Options were:

| Option | Pros | Cons | Decision |
|--------|------|------|----------|
| Foreground loop | Simple, demo-friendly, Ctrl+C to stop | Terminal must stay open | **Chosen** |
| OS cron / launchd | Always on | Ops-heavy, harder to demo in 2–3 hrs | Rejected |
| Sleep until next alarm | Efficient | Complex next-alarm math for v1 | Rejected |

## 4. Core logic — `should_fire`

Edge cases identified up front:

1. **Same minute, multiple loop ticks** → track `last_fired_on` date; fire once per day per alarm
2. **Weekday filters** → empty `days` = daily; else match `mon`–`sun`
3. **One-shot** → disable after first trigger
4. **Second window** → only fire when `second <= 1` so we don’t re-ring mid-minute

All four are unit-tested without sleeping in tests.

## 5. Implementation plan (order of work)

| Phase | Work | Validate |
|-------|------|----------|
| 1 | `models.py` — Alarm, parse_time, should_fire | Unit tests |
| 2 | `storage.py` — JSON CRUD | Round-trip tests |
| 3 | `cli.py` — add, list, remove, enable, disable | CLI smoke test |
| 4 | `scheduler.py` + `audio.py` — run loop | Manual + `demo` command |
| 5 | README, DESIGN.md, AI_USAGE.md | Reviewer reads before code |

## 6. Validation strategy

**Automated (CI-ready):**

```bash
pytest -q   # 10 tests — parsing, should_fire, storage, CLI smoke
```

**Manual (screen recording):**

```bash
python -m alarm_clock demo --seconds 5 --label "Interview demo"
python -m alarm_clock add 07:30 --days mon tue wed thu fri --label "Standup"
python -m alarm_clock list
cat ~/.alarm-clock/alarms.json
```

## 7. If I started over

- Add snooze with proper non-blocking input handling
- Compute sleep-until-next-alarm instead of 1s polling (battery/CPU irrelevant on CLI, but cleaner)
- Ship a `--dry-run` mode that logs would-fire events without sound
