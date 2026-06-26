from __future__ import annotations

import json
from pathlib import Path

from alarm_clock.models import Alarm

DEFAULT_STORE = Path.home() / ".alarm-clock" / "alarms.json"


class AlarmStore:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or DEFAULT_STORE

    def load(self) -> list[Alarm]:
        if not self.path.exists():
            return []
        raw = json.loads(self.path.read_text(encoding="utf-8"))
        if not isinstance(raw, list):
            raise ValueError("Alarm store must be a JSON array")
        return [Alarm.from_dict(item) for item in raw]

    def save(self, alarms: list[Alarm]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = [alarm.to_dict() for alarm in alarms]
        self.path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    def add(self, alarm: Alarm) -> Alarm:
        alarms = self.load()
        alarms.append(alarm)
        self.save(alarms)
        return alarm

    def get(self, alarm_id: str) -> Alarm | None:
        return next((a for a in self.load() if a.id == alarm_id), None)

    def remove(self, alarm_id: str) -> bool:
        alarms = self.load()
        kept = [a for a in alarms if a.id != alarm_id]
        if len(kept) == len(alarms):
            return False
        self.save(kept)
        return True

    def update(self, alarm: Alarm) -> None:
        alarms = self.load()
        for index, existing in enumerate(alarms):
            if existing.id == alarm.id:
                alarms[index] = alarm
                self.save(alarms)
                return
        raise KeyError(f"Alarm not found: {alarm.id}")
