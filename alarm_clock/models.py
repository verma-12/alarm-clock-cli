from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import date, datetime, time
from typing import Any
from uuid import uuid4

WEEKDAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")


@dataclass
class Alarm:
    """A single alarm definition persisted to disk."""

    time: str  # HH:MM (24-hour)
    label: str = ""
    days: list[str] = field(default_factory=list)  # empty = every day
    enabled: bool = True
    one_shot: bool = False
    id: str = field(default_factory=lambda: uuid4().hex[:8])
    last_fired_on: str | None = None  # ISO date YYYY-MM-DD

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Alarm:
        return cls(
            id=data["id"],
            time=data["time"],
            label=data.get("label", ""),
            days=list(data.get("days", [])),
            enabled=bool(data.get("enabled", True)),
            one_shot=bool(data.get("one_shot", False)),
            last_fired_on=data.get("last_fired_on"),
        )

    def parsed_time(self) -> time:
        parts = self.time.split(":")
        if len(parts) != 2:
            raise ValueError(f"Invalid time format: {self.time!r} (expected HH:MM)")
        hour, minute = int(parts[0]), int(parts[1])
        if not (0 <= hour <= 23 and 0 <= minute <= 59):
            raise ValueError(f"Time out of range: {self.time}")
        return time(hour=hour, minute=minute)

    def matches_weekday(self, when: datetime) -> bool:
        if not self.days:
            return True
        today = WEEKDAYS[when.weekday()]
        return today in {d.lower() for d in self.days}

    def should_fire(self, now: datetime) -> bool:
        if not self.enabled:
            return False
        if not self.matches_weekday(now):
            return False
        alarm_time = self.parsed_time()
        if now.time().hour != alarm_time.hour or now.time().minute != alarm_time.minute:
            return False
        if now.time().second > 1:
            return False
        today = now.date().isoformat()
        if self.last_fired_on == today:
            return False
        return True

    def mark_fired(self, on: date | None = None) -> None:
        self.last_fired_on = (on or date.today()).isoformat()
        if self.one_shot:
            self.enabled = False


def parse_time(value: str) -> str:
    """Validate and normalize HH:MM."""
    normalized = value.strip()
    Alarm(time=normalized).parsed_time()
    hour, minute = normalized.split(":")
    return f"{int(hour):02d}:{int(minute):02d}"


def parse_days(values: list[str] | None) -> list[str]:
    if not values:
        return []
    parsed: list[str] = []
    for raw in values:
        day = raw.strip().lower()[:3]
        if day not in WEEKDAYS:
            raise ValueError(f"Invalid weekday {raw!r}; use mon–sun")
        if day not in parsed:
            parsed.append(day)
    return parsed
