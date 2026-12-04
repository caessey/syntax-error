"""Test cases for FEATURE 7: Round-trip calculation (branch feature-round-trip),
plus the shared fuel cost helper."""

import pytest

from trip_features import (MAX_POINTS, build_route_points, calculate_fuel,
                           max_places, route_label)

MANILA = (14.5995, 120.9842)
TAGAYTAY = (14.1153, 120.9621)
BATANGAS = (13.7565, 121.0583)


# ----- Route points ---------------------------------------------------------------
def test_one_way_keeps_points_unchanged():
    assert build_route_points([MANILA, TAGAYTAY], False) == [MANILA, TAGAYTAY]


def test_round_trip_returns_to_start():
    points = build_route_points([MANILA, TAGAYTAY], True)
    assert points == [MANILA, TAGAYTAY, MANILA]


def test_round_trip_with_extra_stop():
    points = build_route_points([MANILA, TAGAYTAY, BATANGAS], True)
    assert points == [MANILA, TAGAYTAY, BATANGAS, MANILA]


def test_round_trip_does_not_change_the_original_list():
    places = [MANILA, TAGAYTAY]
    build_route_points(places, True)
    assert places == [MANILA, TAGAYTAY]


@pytest.mark.parametrize("places", [[], [MANILA]])
def test_route_needs_at_least_two_places(places):
    with pytest.raises(ValueError):
        build_route_points(places, True)


# ----- GraphHopper's 5-point limit ----------------------------------------------
def test_place_limit_depends_on_trip_type():
    assert max_places(False) == MAX_POINTS == 5
    assert max_places(True) == 4


def test_round_trip_never_sends_more_than_five_points():
    four_places = [MANILA, TAGAYTAY, BATANGAS, TAGAYTAY]
    assert len(build_route_points(four_places, True)) == MAX_POINTS
    with pytest.raises(ValueError):
        build_route_points(four_places + [MANILA], True)


def test_one_way_allows_five_places_but_not_six():
    five = [MANILA, TAGAYTAY, BATANGAS, TAGAYTAY, MANILA]
    assert len(build_route_points(five, False)) == 5
    with pytest.raises(ValueError):
        build_route_points(five + [BATANGAS], False)


# ----- Route names --------------------------------------------------------------
def test_route_label_one_way():
    assert route_label(["Manila", "Tagaytay"], False) == "Manila -> Tagaytay"


def test_route_label_round_trip_ends_at_start():
    assert route_label(["Manila", "Tagaytay"], True) == "Manila -> Tagaytay -> Manila"


def test_route_label_custom_arrow():
    assert route_label(["A", "B"], True, arrow="→") == "A → B → A"


# ----- Fuel cost (used by both apps) -----------------------------------------------
def test_fuel_cost_example_from_readme():
    # 120 km at 12 km/L = 10 L; 10 L at 65 per liter = 650
    used, cost = calculate_fuel(120, 12, 65)
    assert used == pytest.approx(10)
    assert cost == pytest.approx(650)


def test_round_trip_doubles_fuel_for_same_road():
    one_way = calculate_fuel(60, 12, 65)[1]
    there_and_back = calculate_fuel(120, 12, 65)[1]
    assert there_and_back == pytest.approx(2 * one_way)


@pytest.mark.parametrize("efficiency, price", [(0, 65), (12, 0), (-1, 65)])
def test_fuel_rejects_zero_or_negative(efficiency, price):
    with pytest.raises(ValueError):
        calculate_fuel(100, efficiency, price)


# ----- Command-line app uses the round trip ------------------------------------------
def test_cli_summary_shows_round_trip(cli, capsys):
    cost = cli.print_summary("Manila -> Tagaytay -> Manila", "car", 120000, 7_200_000,
                             "km", (12, 65), round_trip=True)
    out = capsys.readouterr().out
    assert "Round trip" in out
    assert cost == pytest.approx(650)


def test_cli_summary_without_fuel_returns_none(cli, capsys):
    assert cli.print_summary("A -> B", "bike", 5000, 900_000, "km", None) is None
    assert "One way" in capsys.readouterr().out
