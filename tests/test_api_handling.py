"""Test cases for talking to GraphHopper (Feature 5 error handling and the
original lab's geocoding). requests.get is replaced with a fake, so these
tests run without an API key or internet connection."""

import pytest
import requests

MANILA_HIT = {"hits": [{"point": {"lat": 14.5995, "lng": 120.9842},
                        "name": "Manila", "state": "Metro Manila",
                        "country": "Philippines"}]}


def use_reply(monkeypatch, module, reply=None, error=None):
    """Make module's requests.get return `reply` or raise `error`."""
    def fake_get(*args, **kwargs):
        if error is not None:
            raise error
        return reply
    monkeypatch.setattr(module.requests, "get", fake_get)


# ----- Command-line app: call_api() -------------------------------------------
def test_cli_call_api_success(cli, monkeypatch, fake_reply):
    use_reply(monkeypatch, cli, fake_reply(200, {"paths": []}))
    assert cli.call_api("https://example.test") == (200, {"paths": []})


def test_cli_call_api_no_internet(cli, monkeypatch, capsys):
    use_reply(monkeypatch, cli, error=requests.exceptions.ConnectionError())
    assert cli.call_api("https://example.test") == (None, None)
    assert "internet" in capsys.readouterr().out


def test_cli_call_api_timeout(cli, monkeypatch, capsys):
    use_reply(monkeypatch, cli, error=requests.exceptions.Timeout())
    assert cli.call_api("https://example.test") == (None, None)
    assert "too long" in capsys.readouterr().out


def test_cli_call_api_bad_json(cli, monkeypatch, fake_reply):
    use_reply(monkeypatch, cli, fake_reply(500, bad_json=True))
    assert cli.call_api("https://example.test") == (None, None)


def test_cli_call_api_invalid_key(cli, monkeypatch, fake_reply, capsys):
    use_reply(monkeypatch, cli, fake_reply(401, {"message": "bad key"}))
    status, _ = cli.call_api("https://example.test")
    assert status == 401
    assert "Invalid API key" in capsys.readouterr().out


def test_cli_call_api_limit_reached(cli, monkeypatch, fake_reply, capsys):
    use_reply(monkeypatch, cli, fake_reply(429, {"message": "limit"}))
    status, _ = cli.call_api("https://example.test")
    assert status == 429
    assert "limit" in capsys.readouterr().out


# ----- Command-line app: geocoding() ------------------------------------------
def test_cli_geocoding_found(cli, monkeypatch, fake_reply):
    use_reply(monkeypatch, cli, fake_reply(200, MANILA_HIT))
    status, lat, lng, name = cli.geocoding("Manila", "fake-key")
    assert status == 200
    assert (lat, lng) == (14.5995, 120.9842)
    assert name == "Manila, Metro Manila, Philippines"


def test_cli_geocoding_not_found(cli, monkeypatch, fake_reply):
    use_reply(monkeypatch, cli, fake_reply(200, {"hits": []}))
    status, lat, lng, name = cli.geocoding("Nowhereville", "fake-key")
    assert (lat, lng) == ("null", "null")
    assert name == "Nowhereville"


def test_cli_geocoding_offline(cli, monkeypatch):
    use_reply(monkeypatch, cli, error=requests.exceptions.ConnectionError())
    assert cli.geocoding("Manila", "fake-key")[0] is None


# ----- Window app: call_api(), geocode(), get_route() ----------------------------
def test_gui_geocode_found(gui, monkeypatch, fake_reply):
    use_reply(monkeypatch, gui, fake_reply(200, MANILA_HIT))
    assert gui.geocode("Manila", "fake-key") == (
        14.5995, 120.9842, "Manila, Metro Manila, Philippines")


def test_gui_geocode_not_found_raises(gui, monkeypatch, fake_reply):
    use_reply(monkeypatch, gui, fake_reply(200, {"hits": []}))
    with pytest.raises(gui.ApiError, match="Could not find"):
        gui.geocode("Nowhereville", "fake-key")


@pytest.mark.parametrize("status, words", [
    (401, "Invalid API key"), (429, "API limit"), (400, "Point not found")])
def test_gui_call_api_error_messages(gui, monkeypatch, fake_reply, status, words):
    use_reply(monkeypatch, gui, fake_reply(status, {"message": "Point not found"}))
    with pytest.raises(gui.ApiError, match=words):
        gui.call_api(gui.ROUTE_URL, {})


def test_gui_call_api_no_internet(gui, monkeypatch):
    use_reply(monkeypatch, gui, error=requests.exceptions.ConnectionError())
    with pytest.raises(gui.ApiError, match="internet"):
        gui.call_api(gui.ROUTE_URL, {})


def test_gui_get_route_sends_every_point(gui, monkeypatch, fake_reply):
    sent = {}

    def fake_get(url, params=None, timeout=None):
        sent["params"] = params
        return fake_reply(200, {"paths": [{"distance": 1000, "time": 60000}]})

    monkeypatch.setattr(gui.requests, "get", fake_get)
    path = gui.get_route([(14.6, 121.0), (14.1, 120.9)], "car", "fake-key")
    points = [value for name, value in sent["params"] if name == "point"]
    assert points == ["14.6,121.0", "14.1,120.9"]
    assert path["distance"] == 1000


def test_gui_get_route_no_path_raises(gui, monkeypatch, fake_reply):
    use_reply(monkeypatch, gui, fake_reply(200, {"paths": []}))
    with pytest.raises(gui.ApiError, match="No route found"):
        gui.get_route([(14.6, 121.0), (14.1, 120.9)], "car", "fake-key")
