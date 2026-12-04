"""Test cases that check both apps can be loaded safely.

The command-line app must not ask for input when it is imported. Its main
loop only runs when the file is started directly (python graphhopper_parse-json_7.py).
"""

import builtins
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_cli_import_does_not_ask_for_input(monkeypatch):
    def no_input(*args):
        raise AssertionError("The app asked for input while being imported.")

    monkeypatch.setattr(builtins, "input", no_input)
    path = os.path.join(ROOT, "graphhopper_parse-json_7.py")
    spec = importlib.util.spec_from_file_location("trip_cli_startup", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert callable(module.main)


def test_cli_quits_when_user_types_q(cli, monkeypatch, capsys):
    answers = iter(["q"])
    monkeypatch.setenv("GRAPHHOPPER_API_KEY", "fake-key")
    monkeypatch.setattr(builtins, "input", lambda prompt="": next(answers))
    cli.main()
    assert "Goodbye" in capsys.readouterr().out


def test_gui_module_loads(gui):
    assert gui.MAX_STOPS == 5
    assert hasattr(gui, "TripPlannerApp")
