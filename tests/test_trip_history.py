"""Test cases for FEATURE 8: Trip history log (branch feature-trip-history).
Each test uses its own temporary history file, so the real
trip_history.json is never touched."""

import json
from datetime import datetime

import pytest

from trip_features import (clear_history, format_history, load_history,
                           make_history_entry, save_to_history)

WHEN = datetime(2026, 12, 5, 9, 30)


@pytest.fixture
def history_file(tmp_path):
    return str(tmp_path / "trip_history.json")


def sample_entry(route="Manila -> Tagaytay", **extra):
    return make_history_entry(route, "car", 60000, 5_400_000, "km", when=WHEN, **extra)


# ----- Building one record ------------------------------------------------------
def test_entry_has_readable_values():
    entry = sample_entry(round_trip=True, fuel_cost=325.456)
    assert entry == {
        "date": "2026-12-05 09:30", "route": "Manila -> Tagaytay", "vehicle": "car",
        "distance": 60.0, "units": "km", "minutes": 90, "round_trip": True,
        "fuel_cost": 325.46,
    }


def test_entry_in_miles():
    entry = make_history_entry("A -> B", "foot", 1609.34, 60000, "mi", when=WHEN)
    assert entry["distance"] == pytest.approx(1.0)
    assert entry["fuel_cost"] is None


# ----- Saving and loading -----------------------------------------------------------
def test_missing_file_gives_empty_history(history_file):
    assert load_history(history_file) == []


def test_save_then_load(history_file):
    save_to_history(sample_entry(), history_file)
    history = load_history(history_file)
    assert len(history) == 1
    assert history[0]["route"] == "Manila -> Tagaytay"


def test_newest_trip_is_first(history_file):
    save_to_history(sample_entry("First"), history_file)
    save_to_history(sample_entry("Second"), history_file)
    assert [trip["route"] for trip in load_history(history_file)] == ["Second", "First"]


def test_history_keeps_only_the_limit(history_file):
    for number in range(25):
        save_to_history(sample_entry("Trip " + str(number)), history_file, limit=20)
    history = load_history(history_file)
    assert len(history) == 20
    assert history[0]["route"] == "Trip 24"


def test_file_is_valid_json(history_file):
    save_to_history(sample_entry(), history_file)
    with open(history_file, encoding="utf-8") as file:
        assert isinstance(json.load(file), list)


def test_damaged_file_does_not_crash(history_file):
    with open(history_file, "w", encoding="utf-8") as file:
        file.write("{ this is not json")
    assert load_history(history_file) == []
    save_to_history(sample_entry(), history_file)      # starts a fresh history
    assert len(load_history(history_file)) == 1


def test_clear_history(history_file):
    save_to_history(sample_entry(), history_file)
    clear_history(history_file)
    assert load_history(history_file) == []
    clear_history(history_file)                         # clearing twice is fine


# ----- Showing the history ----------------------------------------------------------
def test_format_empty_history():
    assert format_history([]) == ["No trips saved yet."]


def test_format_shows_trip_details():
    line = format_history([sample_entry(round_trip=True, fuel_cost=650)])[0]
    for words in ("1.", "2026-12-05 09:30", "Manila -> Tagaytay", "car", "round trip",
                  "60.00 km", "90 min", "fuel 650.00"):
        assert words in line


def test_format_one_way_without_fuel():
    line = format_history([sample_entry()])[0]
    assert "one way" in line
    assert "fuel" not in line


# ----- Command-line app shows the history -----------------------------------------
def test_cli_show_history(cli, monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path)               # history file lands in a temp folder
    save_to_history(sample_entry())
    cli.show_history()
    out = capsys.readouterr().out
    assert "TRIP HISTORY" in out
    assert "Manila -> Tagaytay" in out
