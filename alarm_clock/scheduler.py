from __future__ import annotations

import sys
import time
from datetime import datetime

from alarm_clock.audio import play_alert
from alarm_clock.models import Alarm
from alarm_clock.storage import AlarmStore


def format_alarm_line(alarm: Alarm) -> str:
    days = "daily" if not alarm.days else ",".join(alarm.days)
    status = "on" if alarm.enabled else "off"
    kind = "once" if alarm.one_shot else "repeat"
    label = f' "{alarm.label}"' if alarm.label else ""
    return f"{alarm.id}  {alarm.time}  [{days}]  [{kind}]  ({status}){label}"


def list_alarms(store: AlarmStore) -> str:
    alarms = store.load()
    if not alarms:
        return "No alarms set. Use: alarm-clock add 07:30 --label \"Wake up\""
    lines = ["ID        TIME   SCHEDULE        TYPE      STATUS", "-" * 56]
    lines.extend(format_alarm_line(a) for a in sorted(alarms, key=lambda x: x.time))
    return "\n".join(lines)


def run_loop(store: AlarmStore, tick_seconds: float = 1.0) -> None:
    """Foreground scheduler — checks every second and rings matching alarms."""
    print("Alarm clock running. Press Ctrl+C to stop.")
    print(f"Store: {store.path}")
    print(list_alarms(store))
    print("-" * 56)

    try:
        while True:
            now = datetime.now()
            for alarm in store.load():
                if alarm.should_fire(now):
                    _ring(store, alarm, now)
            time.sleep(tick_seconds)
    except KeyboardInterrupt:
        print("\nStopped.")


def _ring(store: AlarmStore, alarm: Alarm, now: datetime) -> None:
    alarm.mark_fired(now.date())
    store.update(alarm)
    banner = alarm.label or "Alarm"
    print(f"\n*** ALARM [{alarm.time}] — {banner} ***")
    play_alert(banner)
    print("Dismissed. (one trigger per minute per alarm)")
    sys.stdout.flush()


def run_demo(seconds: int, label: str) -> None:
    """Ring once after a countdown — validates audio path without waiting for clock time."""
    print(f"Demo alarm in {seconds}s — {label!r}. Press Ctrl+C to cancel.")
    try:
        for remaining in range(seconds, 0, -1):
            print(f"  {remaining}...", flush=True)
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nCancelled.")
        return
    print(f"\n*** DEMO ALARM — {label} ***")
    play_alert(label or "Demo")
    print("Done.")
