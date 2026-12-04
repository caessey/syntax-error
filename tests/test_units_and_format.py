"""Test cases for the existing helpers from Project Activity 3:
distance units (Feature 2), table text (Feature 4) and the window app's
duration and input checks (Feature 6)."""

import pytest


# ----- Feature 2: kilometers and miles ---------------------------------------
def test_cli_meters_to_kilometers(cli):
    assert cli.convert_distance(12500, "km") == pytest.approx(12.5)


def test_cli_meters_to_miles(cli):
    assert cli.convert_distance(1609.34, "mi") == pytest.approx(1.0, rel=1e-4)


def test_cli_zero_distance(cli):
    assert cli.convert_distance(0, "km") == 0


def test_gui_and_cli_convert_the_same_way(cli, gui):
    for meters in (0, 850, 42195, 250000):
        for units in ("km", "mi"):
            assert gui.convert_distance(meters, units) == pytest.approx(
                cli.convert_distance(meters, units))


# ----- Feature 4: directions table text --------------------------------------
def test_shorten_keeps_short_text(cli):
    assert cli.shorten("Turn left", 44) == "Turn left"


def test_shorten_cuts_long_text_to_width(cli):
    text = "Continue onto South Luzon Expressway toward Calamba and Batangas"
    result = cli.shorten(text, 44)
    assert len(result) == 44
    assert result.endswith("...")


# ----- Feature 6: window app helpers -----------------------------------------
def test_format_duration_hh_mm_ss(gui):
    assert gui.format_duration(3_723_000) == "01:02:03"


def test_format_duration_zero(gui):
    assert gui.format_duration(0) == "00:00:00"


def test_friendly_duration_hours(gui):
    assert gui.friendly_duration(9_300_000) == "2h 35m"


def test_friendly_duration_minutes_only(gui):
    assert gui.friendly_duration(1_080_000) == "18 min"


def test_friendly_duration_never_shows_zero_minutes(gui):
    assert gui.friendly_duration(5_000) == "1 min"


def test_parse_positive_empty_box_means_skip(gui):
    assert gui.parse_positive("   ", "Price") is None


def test_parse_positive_reads_numbers(gui):
    assert gui.parse_positive(" 12.5 ", "Km per liter") == 12.5


@pytest.mark.parametrize("text", ["abc", "0", "-3"])
def test_parse_positive_rejects_bad_input(gui, text):
    with pytest.raises(ValueError):
        gui.parse_positive(text, "Price")
