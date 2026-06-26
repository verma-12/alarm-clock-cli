from __future__ import annotations

import argparse
import sys
from pathlib import Path

from alarm_clock.models import Alarm, parse_days, parse_time
from alarm_clock.scheduler import list_alarms, run_demo, run_loop
from alarm_clock.storage import AlarmStore


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="alarm-clock",
        description="A simple CLI alarm clock — set alarms, list them, run the scheduler.",
    )
    parser.add_argument(
        "--store",
        type=Path,
        default=None,
        help="Path to alarms JSON file (default: ~/.alarm-clock/alarms.json)",
    )

    sub = parser.add_subcommands = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="Add a new alarm")
    add.add_argument("time", help="Alarm time in 24h HH:MM, e.g. 07:30")
    add.add_argument("--label", default="", help="Optional label")
    add.add_argument(
        "--days",
        nargs="+",
        metavar="DAY",
        help="Repeat on weekdays (mon tue ...). Omit for daily.",
    )
    add.add_argument("--once", action="store_true", help="Disable after first trigger")

    sub.add_parser("list", help="List all alarms")

    remove = sub.add_parser("remove", help="Remove an alarm by ID")
    remove.add_argument("id", help="Alarm ID from list command")

    enable = sub.add_parser("enable", help="Enable an alarm")
    enable.add_argument("id")

    disable = sub.add_parser("disable", help="Disable an alarm")
    disable.add_argument("id")

    sub.add_parser("run", help="Run the alarm scheduler (foreground, Ctrl+C to stop)")

    demo = sub.add_parser("demo", help="Ring a test alarm after N seconds (manual QA / demo)")
    demo.add_argument("--seconds", type=int, default=5, help="Seconds until alert (default: 5)")
    demo.add_argument("--label", default="Demo alarm", help="Label shown when ringing")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    store = AlarmStore(args.store)

    try:
        if args.command == "add":
            alarm = Alarm(
                time=parse_time(args.time),
                label=args.label.strip(),
                days=parse_days(args.days),
                one_shot=args.once,
            )
            store.add(alarm)
            print(f"Added alarm {alarm.id} at {alarm.time}")
            return 0

        if args.command == "list":
            print(list_alarms(store))
            return 0

        if args.command == "remove":
            if store.remove(args.id):
                print(f"Removed alarm {args.id}")
                return 0
            print(f"Alarm not found: {args.id}", file=sys.stderr)
            return 1

        if args.command in ("enable", "disable"):
            alarm = store.get(args.id)
            if alarm is None:
                print(f"Alarm not found: {args.id}", file=sys.stderr)
                return 1
            alarm.enabled = args.command == "enable"
            store.update(alarm)
            print(f"Alarm {args.id} {'enabled' if alarm.enabled else 'disabled'}")
            return 0

        if args.command == "run":
            run_loop(store)
            return 0

        if args.command == "demo":
            if args.seconds < 1:
                print("Error: --seconds must be at least 1", file=sys.stderr)
                return 1
            run_demo(args.seconds, args.label.strip())
            return 0

    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
