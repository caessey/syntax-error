"""Shared test setup for Team Syntax Error's GraphHopper Trip Planner.

The command-line file name has a dash in it (graphhopper_parse-json_7.py),
so it cannot be imported with a normal import line. The `cli` fixture loads
it by its file path instead.

No test talks to the real GraphHopper API. Every network call is replaced
with a fake reply, so the tests need no API key and no internet.
"""

import importlib.util
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


@pytest.fixture(scope="session")
def cli():
    """The command-line app, loaded as a module (its main loop does not run)."""
    path = os.path.join(ROOT, "graphhopper_parse-json_7.py")
    spec = importlib.util.spec_from_file_location("trip_cli", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="session")
def gui():
    """The window app's logic functions. No window is opened."""
    pytest.importorskip("tkinter")
    import trip_planner_gui
    return trip_planner_gui


class FakeReply:
    """Stands in for the reply object that requests.get() returns."""

    def __init__(self, status_code, data=None, bad_json=False):
        self.status_code = status_code
        self._data = data if data is not None else {}
        self._bad_json = bad_json

    def json(self):
        if self._bad_json:
            raise ValueError("not JSON")
        return self._data


@pytest.fixture
def fake_reply():
    return FakeReply
