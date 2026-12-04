# GraphHopper Trip Planner

[![CI - Automated Tests](https://github.com/caessey/syntax-error/actions/workflows/tests.yml/badge.svg)](https://github.com/caessey/syntax-error/actions/workflows/tests.yml)

DEVASC Project Activities 3 and 4, Team Syntax Error

A Python command-line app that plans routes using the GraphHopper Geocoding and Routing APIs. It enhances the final code from Cisco DEVASC Lab 4.9.2, "Integrate a REST API in a Python Application". The lab now uses GraphHopper in place of MapQuest.

## Features

| # | Feature | Branch |
|---|---------|--------|
| 1 | Colored output for headings, success, warning and error messages | `feature-ui-colors` |
| 2 | Numbered travel mode menu (car, bike, foot) and a kilometers/miles choice | `feature-units-mode` |
| 3 | Multiple stops, up to 5 places in one route | `feature-multi-stops` |
| 4 | Trip summary, turn-by-turn directions table, and a fuel cost estimate for car trips | `feature-summary-table` |
| 5 | Export to .txt/.csv, clear error messages, and an API key prompt so the key is never stored in the code | `feature-export-errors` |
| 6 | Step-by-step window version (GUI) with a route preview map | `feature-gui` |
| 7 | Round-trip calculation: the route returns to the starting point (Activity 4) | `feature-round-trip` |
| 8 | Trip history log: every trip is saved and can be viewed later (Activity 4) | `feature-trip-history` |
| 9 | Philippine locations only: searches stay inside the Philippines and fictional places (Encantadia, Biringan) are blocked (Activity 4) | `feature-ph-locations` |

## Requirements

- Python 3
- The `requests` library: `pip install requests`
- A free GraphHopper API key from https://graphhopper.com (Dashboard → API Keys)

## How to run

```
git clone https://github.com/caessey/syntax-error.git
cd syntax-error
python3 graphhopper_parse-json_7.py
```

When asked, paste your GraphHopper API key. You can also set it as an environment variable named `GRAPHHOPPER_API_KEY` so the app does not ask.

Type `q` at any prompt to quit. Type `h` at the travel mode prompt to see your trip history.

### Window version (GUI)

```
python3 trip_planner_gui.py
```

The window works in 3 steps:

1. **Trip Settings:** paste your API key, pick Car, Bike or Foot, choose kilometers or miles, pick One way or Round trip, and optionally enter fuel efficiency and price.
2. **Set Your Route:** enter From and To, click **+ Add stop** for up to 3 more stops (2 for a round trip), then click **Find Route** to see the route drawn with pins.
3. **Trip Summary:** see distance, duration, stops and fuel cost, read the turn-by-turn directions, click **Save as CSV** or **Save as TXT**, or click **Trip History** to see past trips.

The window uses Tkinter, which comes with Python on Windows and macOS. On Ubuntu, install it with `sudo apt install python3-tk` if it is missing.

## Example

1. Travel mode: `1` (Car)
2. Units: `1` (Kilometers)
3. Trip type: `2` (Round trip)
4. Starting location: `Quezon City`
5. Destination: `Tagaytay`
6. Next stop: `Batangas City`, then press Enter to finish
7. Fuel efficiency `12` km/L, price `65` per liter (or press Enter to skip)
8. Save as `2` (.csv)

The app plans Quezon City, Tagaytay, Batangas City and back to Quezon City. It shows a trip summary and a directions table, adds the trip to `trip_history.json`, then saves it to a file such as `trip_20261103_200032.csv`.

## Code structure

Each feature is marked in the code with a `# FEATURE n` comment header.

| Function | What it does |
|----------|--------------|
| `info()`, `success()`, `warning()`, `error()`, `heading()` | Print colored messages (Feature 1) |
| `convert_distance()` | Converts meters to km or miles (Feature 2) |
| `shorten()`, `ask_number()`, `print_summary()`, `print_directions()` | Trip summary, fuel cost and directions table (Feature 4) |
| `get_api_key()` | Reads the API key from the environment or asks the user (Feature 5) |
| `call_api()` | Sends API requests and handles network, key and limit errors (Feature 5) |
| `export_trip()` | Saves the trip to .txt or .csv (Feature 5) |
| `geocoding()` | Turns a place name into coordinates (from the original lab) |
| `show_history()` | Prints the saved trips (Feature 8) |
| `main()` | The main loop: trip settings, stops, routing, summary, history and export |

`trip_features.py` holds the Activity 4 logic shared by both apps. It has no input or window code, so it is easy to test.

| Function | What it does |
|----------|--------------|
| `max_places()`, `build_route_points()`, `route_label()` | Round-trip route points and names (Feature 7) |
| `calculate_fuel()` | Fuel used and fuel cost, used by both apps |
| `make_history_entry()`, `save_to_history()`, `load_history()`, `clear_history()`, `format_history()` | Trip history log in `trip_history.json` (Feature 8) |
| `check_place_name()`, `is_fictional_place()`, `pick_philippine_hit()`, `in_philippines()`, `bbox_param()` | Philippine-only search and fictional place blocking (Feature 9) |

The command-line app only runs `main()` when the file is started directly, so the tests can import it without it asking for input.

## Automated tests

The tests are in the `tests/` folder and use pytest. They replace every GraphHopper call with a fake reply, so they need no API key and no internet.

```
pip install -r requirements.txt -r requirements-dev.txt
pytest -v
```

| File | What it tests |
|------|---------------|
| `test_units_and_format.py` | km/miles conversion, table text, durations, fuel input checks |
| `test_api_handling.py` | geocoding, routing, and error messages for no internet, timeouts, bad key and API limit |
| `test_app_startup.py` | both apps load safely; the command-line app quits on `q` |
| `test_round_trip.py` | round-trip points, the 5-point limit, route names, fuel cost (Feature 7) |
| `test_trip_history.py` | saving, loading, limit, damaged file, clearing and showing history (Feature 8) |
| `test_ph_locations.py` | fictional places blocked, real places allowed, results outside the Philippines rejected, both apps send the Philippine search area (Feature 9) |

## CI/CD pipeline (GitHub Actions)

`.github/workflows/tests.yml` runs automatically on every push to any branch and on every pull request into `main`:

1. Check out the code on a fresh Ubuntu machine
2. Set up Python 3.12 and install the requirements
3. Check for syntax errors and undefined names with flake8
4. Run all pytest test cases and save the report as a download (`test-results`)

`main` is protected: a pull request can only be merged when the **Run tests** check passes. See the results in the **Actions** tab, or on each pull request.

## How to continue the project

1. Create a new branch from `main`, for example `feature-route-map`.
2. Add your feature as a new function with a `# FEATURE n` header and a docstring.
3. Add test cases for it in `tests/` and run `pytest` before you push.
4. Open a pull request into `main`. Wait for the **Run tests** check to pass and ask a teammate to review it before merging.

## Backlog (future enhancements)

- Interactive map of the route
- Avoid tolls or highways option
- Live weather at the destination
- Web version that runs in a browser
