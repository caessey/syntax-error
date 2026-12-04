"""
GraphHopper Trip Planner - Shared trip logic (Project Activity 4)
=================================================================
Team Syntax Error

This module holds the logic for the backlog features added in
Project Activity 4. It has no input(), print() or window code, so the
command-line app (graphhopper_parse-json_7.py), the window app
(trip_planner_gui.py) and the automated tests (tests/) can all use it.

    FEATURE 7  Round-trip calculation   (branch feature-round-trip)

Shared helper:
    calculate_fuel()  fuel used and fuel cost, used by both apps
"""

MAX_POINTS = 5          # GraphHopper's free plan allows up to 5 points per route


# ---------------------------------------------------------------------------
# Shared helper: fuel estimate
# ---------------------------------------------------------------------------
def calculate_fuel(distance, efficiency, price):
    """Return (fuel_used, fuel_cost) for a car trip.

    distance    trip distance in km or miles
    efficiency  km per liter, or miles per gallon (same unit as distance)
    price       price per liter, or per gallon
    Raises ValueError if efficiency or price is not more than 0.
    """
    if efficiency <= 0:
        raise ValueError("Fuel efficiency must be more than 0.")
    if price <= 0:
        raise ValueError("Fuel price must be more than 0.")
    fuel_used = distance / efficiency
    return fuel_used, fuel_used * price


# ---------------------------------------------------------------------------
# FEATURE 7: Round-trip calculation (branch feature-round-trip)
# A round trip adds the starting point again at the end, so GraphHopper
# plans the real road back home instead of us just doubling the distance.
# ---------------------------------------------------------------------------
def max_places(round_trip):
    """How many places the user may type.

    A round trip uses one of the 5 GraphHopper points for the return to the
    start, so the user can type 4 places instead of 5."""
    return MAX_POINTS - 1 if round_trip else MAX_POINTS


def build_route_points(points, round_trip):
    """Return the list of points to send to GraphHopper.

    points      list of places in order, e.g. [(lat, lng), (lat, lng)]
    round_trip  True to come back to the first place at the end
    Raises ValueError for fewer than 2 places or too many places."""
    points = list(points)
    if len(points) < 2:
        raise ValueError("A route needs at least a start and a destination.")
    if len(points) > max_places(round_trip):
        raise ValueError("Too many places. The limit is "
                         + str(max_places(round_trip)) + " for this trip type.")
    if round_trip:
        points.append(points[0])
    return points


def route_label(names, round_trip, arrow="->"):
    """Join place names for display, e.g. 'Manila -> Tagaytay -> Manila'."""
    names = list(names)
    if round_trip and names:
        names.append(names[0])
    return (" " + arrow + " ").join(names)
