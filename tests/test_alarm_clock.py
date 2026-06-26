import json
from datetime import datetime
from pathlib import Path

import pytest

from alarm_clock.models import Alarm, parse_days, parse_time
from alarm_clock.storage import AlarmStore


def test_parse_time_normalizes():
    assert parse_time("7:5") == "07:05"
    assert parse_time("23:59") == "23:59"


def test_parse_time_rejects_invalid():
    with pytest.raises(ValueError):
        parse_time("25:00")
    with pytest.raises(ValueError):
        parse_time("bad")


def test_parse_days():
    assert parse_days(["Mon", "fri"]) == ["mon", "fri"]
    with pytest.raises(ValueError):
        parse_days(["xyz"])


def test_should_fire_daily_alarm():
    alarm = Alarm(time="07:30", id="a1")
    when = datetime(2026, 6, 24, 7, 30, 0)
    assert alarm.should_fire(when) is True


def test_should_not_fire_same_minute_twice():
    alarm = Alarm(time="07:30", id="a1")
    when = datetime(2026, 6, 24, 7, 30, 0)
    alarm.mark_fired(when.date())
    assert alarm.should_fire(when) is False


def test_should_respect_weekday_filter():
    alarm = Alarm(time="07:30", days=["mon"], id="a1")
    tuesday = datetime(2026, 6, 24, 7, 30, 0)  # Wednesday — not Monday
    assert alarm.should_fire(tuesday) is False


def test_one_shot_disables_after_fire():
    alarm = Alarm(time="07:30", one_shot=True, id="a1")
    alarm.mark_fired()
    assert alarm.enabled is False


def test_storage_roundtrip(tmp_path: Path):
    store = AlarmStore(tmp_path / "alarms.json")
    alarm = Alarm(time="08:00", label="Standup", id="abc")
    store.add(alarm)
    loaded = store.load()
    assert len(loaded) == 1
    assert loaded[0].label == "Standup"


def test_storage_remove(tmp_path: Path):
    store = AlarmStore(tmp_path / "alarms.json")
    alarm = Alarm(time="08:00", id="x1")
    store.add(alarm)
    assert store.remove("x1") is True
    assert store.load() == []
    assert store.remove("missing") is False


def test_cli_add_and_list(tmp_path: Path, capsys):
    store_path = tmp_path / "alarms.json"
    from alarm_clock.cli import main

    assert main(["--store", str(store_path), "add", "07:30", "--label", "Wake"]) == 0
    assert main(["--store", str(store_path), "list"]) == 0
    out = capsys.readouterr().out
    assert "07:30" in out
    assert "Wake" in out
    data = json.loads(store_path.read_text())
    assert data[0]["time"] == "07:30"


def test_demo_command(capsys):
    from alarm_clock.cli import main

    assert main(["demo", "--seconds", "1", "--label", "Quick"]) == 0
    out = capsys.readouterr().out
    assert "DEMO ALARM" in out
    assert "Quick" in out
