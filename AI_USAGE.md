# AI Usage

The brief asked to **use AI before coding** and show that thinking. Below is exactly how I used it — and where I did **not** let AI drive.

## Tool

- **Cursor (Claude)** — scoped in short sessions with a clear question each time
- **pytest** — my verification, not AI’s

## How I used AI (precise workflow)

### Session 1 — Problem definition (before any code)

**Prompt:**

> “Here is the take-home: CLI alarm clock, no web, no DB, no detailed spec, 2–3 hours. They evaluate problem definition and AI direction, not feature count. What is a tight MVP scope, and what should I explicitly cut?”

**AI output:** Long list including SQLite, Rich UI, snooze, cron integration, timezone support.

**What I kept:** add/list/remove/run, JSON persistence, weekday repeat, tests on time logic.

**What I rejected:** SQLite (violates spec), Rich/Typer (unnecessary deps), background daemon (ops creep), snooze v1 (TTY complexity).

**My artifact:** [DESIGN.md](./DESIGN.md) — written from this session, edited by me.

---

### Session 2 — Architecture (still before code)

**Prompt:**

> “Minimal Python package layout for CLI alarm clock: argparse, JSON store, foreground scheduler. Where should should_fire logic live?”

**AI output:** Suggested 6–8 modules including separate `validators.py` and `config.py`.

**What I kept:** 5 modules — `cli`, `models`, `storage`, `scheduler`, `audio`.

**What I rejected:** Extra files that would each hold one function.

---

### Session 3 — Implementation (targeted, not “build everything”)

I did **not** paste “build the whole app.” I asked for one slice at a time:

| Prompt | I reviewed for |
|--------|----------------|
| “Implement should_fire with last_fired_on and weekday filter” | Off-by-one on minutes, timezone assumptions |
| “JSON AlarmStore with add/remove/update” | Atomic write not needed for MVP; readable JSON yes |
| “argparse subcommands add/list/run” | Exit codes, `--store` override for tests |

After each slice: **read diff → run pytest → fix myself** before next prompt.

---

### Session 4 — Tests (AI draft, I chose scenarios)

**Prompt:**

> “pytest tests for should_fire and storage without sleeping in run loop”

**AI output:** Basic happy path.

**What I added:** same-minute double fire, weekday mismatch, one-shot disable, CLI integration with temp `--store` path.

---

### Session 5 — Docs (AI outline, my voice)

AI drafted README bullets. I rewrote opening to lead with **problem statement**, linked DESIGN.md, and added a **screen-recording script** so reviewers see process, not just output.

## What AI did well

- Faster scaffolding for repetitive code (argparse, dataclass boilerplate)
- Reminding me of edge cases (fire twice in same minute)
- Draft doc structure

## What AI did poorly (and I fixed)

| AI mistake | My fix |
|------------|--------|
| Suggested SQLite | JSON file per spec |
| Suggested `schedule` library | stdlib `sleep` loop — easier to read |
| Over-nested package | Flat `alarm_clock/` with 5 files |
| Generic README opening | Problem-first README + DESIGN.md |

## Example prompts (real pattern)

```
1. “Scope MVP for CLI alarm clock in 2–3 hours — in/out of scope table”
2. “should_fire logic: daily, weekdays, once per minute, one-shot — edge cases?”
3. “pytest for storage round-trip using tmp_path, no real ~/.alarm-clock”
4. “Reject: rewrite this with Typer and SQLite” → I did not run this
```

## Verification (I ran, AI did not)

```bash
pip install -e ".[dev]"
pytest -q                    # 10 passed
python -m alarm_clock demo --seconds 5 --label "Test"
python -m alarm_clock add 07:30 --once --label "Wake"
python -m alarm_clock list
```

## Production follow-ups (my list, not AI’s)

- Snooze with proper async input
- Sleep-until-next-alarm instead of 1s polling
- launchd example for always-on Mac use

## Summary for reviewers

| Question | Answer |
|----------|--------|
| Did you use AI? | Yes — Cursor, in **scoped sessions** |
| Did AI build the app for you? | No — I defined scope in DESIGN.md, rejected over-engineering, wrote/reviewed core logic |
| How do we know it works? | pytest + `demo` command + inspectable JSON store |

**AI was a sparring partner and typist. Engineering decisions and validation were mine.**
