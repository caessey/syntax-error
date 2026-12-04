"""
GraphHopper Trip Planner - Shared trip logic (Project Activity 4)
=================================================================
Team Syntax Error

This module holds the logic for the two backlog features added in
Project Activity 4. It has no input(), print() or window code, so the
command-line app (graphhopper_parse-json_7.py), the window app
(trip_planner_gui.py) and the automated tests (tests/) can all use it.

    FEATURE 7  Round-trip calculation   (branch feature-round-trip)
    FEATURE 8  Trip history log         (branch feature-trip-history)

Shared helper:
    calculate_fuel()  fuel used and fuel cost, used by both apps
"""

import json
import os
from datetime import datetime

MAX_POINTS = 5          # GraphHopper's free plan allows up to 5 points per route
HISTORY_FILE = "trip_history.json"
MAX_HISTORY = 20        # only the newest 20 trips are kept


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


# ---------------------------------------------------------------------------
# FEATURE 8: Trip history log (branch feature-trip-history)
# Every planned trip is saved to trip_history.json in the current folder,
# newest first, so the user can look back at past trips.
# ---------------------------------------------------------------------------
def make_history_entry(route, vehicle, meters, milliseconds, units,
                       round_trip=False, fuel_cost=None, when=None):
    """Build one history record (a plain dictionary that JSON can store)."""
    if when is None:
        when = datetime.now()
    km = meters / 1000
    distance = km if units == "km" else km / 1.60934
    return {
        "date": when.strftime("%Y-%m-%d %H:%M"),
        "route": route,
        "vehicle": vehicle,
        "distance": round(distance, 2),
        "units": units,
        "minutes": round(milliseconds / 60000),
        "round_trip": bool(round_trip),
        "fuel_cost": None if fuel_cost is None else round(fuel_cost, 2),
    }


def load_history(path=HISTORY_FILE):
    """Read past trips, newest first. A missing or damaged file gives []."""
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)
    except (OSError, ValueError):
        return []
    if not isinstance(data, list):
        return []
    return [entry for entry in data if isinstance(entry, dict)]


def save_to_history(entry, path=HISTORY_FILE, limit=MAX_HISTORY):
    """Add a trip to the top of the history file and keep only `limit` trips.
    Returns the updated list."""
    history = [entry] + load_history(path)
    history = history[:limit]
    with open(path, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=2)
    return history


def clear_history(path=HISTORY_FILE):
    """Delete all saved trips."""
    if os.path.exists(path):
        os.remove(path)


def format_history(entries):
    """Turn history records into readable lines, one per trip."""
    if not entries:
        return ["No trips saved yet."]
    lines = []
    for number, entry in enumerate(entries, start=1):
        kind = "round trip" if entry.get("round_trip") else "one way"
        line = "{0}. {1}  {2}  ({3}, {4})  {5:.2f} {6}, {7} min".format(
            number, entry.get("date", "?"), entry.get("route", "?"),
            entry.get("vehicle", "?"), kind, entry.get("distance", 0),
            entry.get("units", "km"), entry.get("minutes", 0))
        if entry.get("fuel_cost") is not None:
            line += ", fuel {0:,.2f}".format(entry["fuel_cost"])
        lines.append(line)
    return lines
