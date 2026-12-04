"""Test cases for FEATURE 9: Philippine location validation
(branch feature-ph-locations). Only real places inside the Philippines can
be used, and fictional places are blocked before any API call."""

import pytest

from trip_features import (check_place_name, in_philippines, is_fictional_place,
                           pick_philippine_hit)


def hit(name, lat, lng, country="Philippines", **extra):
    return dict({"name": name, "point": {"lat": lat, "lng": lng}, "country": country}, **extra)


UST = hit("University of Santo Tomas", 14.6096, 120.9894, state="Metro Manila")
BALANGA = hit("Balanga", 14.6760, 120.5363, state="Bataan")
USTARITZ = hit("Ustaritz", 43.3986, -1.4567, country="France")
SAN_JOSE_US = hit("San Jose", 37.3382, -121.8863, country="United States")


# ----- Fictional places ----------------------------------------------------------
@pytest.mark.parametrize("text", ["Encantadia", "encantadia", "  ENCANTADIA ", "Lireo",
                                  "Biringan", "Biringan City", "biringan city, samar",
                                  "Hogwarts", "Wakanda"])
def test_fictional_places_are_blocked(text):
    assert is_fictional_place(text)
    with pytest.raises(ValueError, match="fictional"):
        check_place_name(text)


@pytest.mark.parametrize("text", ["Balanga, Bataan", "University of Santo Tomas",
                                  "SM North EDSA", "Shangri-La Plaza", "Tagaytay",
                                  "Calbayog City, Samar"])
def test_real_places_are_allowed(text):
    assert not is_fictional_place(text)
    check_place_name(text)                  # no error


def test_blocking_uses_whole_words_only():
    # "Lireo" is fictional, but a longer word that only contains it is not blocked
    assert not is_fictional_place("Lireostreet")


def test_empty_place_is_rejected():
    with pytest.raises(ValueError, match="enter a location"):
        check_place_name("   ")


# ----- Inside the Philippines --------------------------------------------------------
@pytest.mark.parametrize("lat, lng", [(14.5995, 120.9842),    # Manila
                                      (7.1907, 125.4553),     # Davao
                                      (20.4487, 121.9702)])   # Batanes
def test_points_inside_the_philippines(lat, lng):
    assert in_philippines(lat, lng)


@pytest.mark.parametrize("lat, lng", [(43.3986, -1.4567),     # France
                                      (1.3521, 103.8198),     # Singapore
                                      (25.0330, 121.5654)])   # Taipei
def test_points_outside_the_philippines(lat, lng):
    assert not in_philippines(lat, lng)


def test_picks_the_philippine_result():
    assert pick_philippine_hit([UST]) == UST


def test_foreign_result_is_rejected():
    # The real case from our testing: "ust" matched Ustaritz, France
    assert pick_philippine_hit([USTARITZ]) is None


def test_skips_foreign_results_and_keeps_the_philippine_one():
    assert pick_philippine_hit([USTARITZ, SAN_JOSE_US, BALANGA]) == BALANGA


def test_country_name_must_match_even_inside_the_area():
    # A point inside the area but labeled with another country is not trusted
    odd = hit("Border point", 10.0, 120.0, country="Malaysia")
    assert pick_philippine_hit([odd]) is None


def test_country_code_ph_is_accepted():
    coded = hit("Cebu City", 10.3157, 123.8854, country="", countrycode="ph")
    assert pick_philippine_hit([coded]) == coded


def test_no_results_gives_none():
    assert pick_philippine_hit([]) is None


# ----- Both apps use the check -------------------------------------------------------
def test_gui_geocode_sends_philippine_area(gui, monkeypatch, fake_reply):
    sent = {}

    def fake_get(url, params=None, timeout=None):
        sent["params"] = params
        return fake_reply(200, {"hits": [UST]})

    monkeypatch.setattr(gui.requests, "get", fake_get)
    lat, lng, name = gui.geocode("University of Santo Tomas", "fake-key")
    assert sent["params"]["bbox"] == "116.0,4.5,127.0,21.5"
    assert name == "University of Santo Tomas, Metro Manila, Philippines"


def test_gui_geocode_rejects_foreign_place(gui, monkeypatch, fake_reply):
    monkeypatch.setattr(gui.requests, "get", lambda *a, **k: fake_reply(200, {"hits": [USTARITZ]}))
    with pytest.raises(gui.ApiError, match="in the Philippines"):
        gui.geocode("ust", "fake-key")


def test_gui_fictional_place_never_calls_api(gui, monkeypatch):
    def no_call(*args, **kwargs):
        raise AssertionError("The API was called for a fictional place.")

    monkeypatch.setattr(gui.requests, "get", no_call)
    with pytest.raises(gui.ApiError, match="fictional"):
        gui.geocode("Encantadia", "fake-key")


def test_cli_geocoding_rejects_foreign_place(cli, monkeypatch, fake_reply, capsys):
    monkeypatch.setattr(cli.requests, "get", lambda *a, **k: fake_reply(200, {"hits": [USTARITZ]}))
    status, lat, lng, name = cli.geocoding("ust", "fake-key")
    assert (lat, lng) == ("null", "null")
    assert "in the Philippines" in capsys.readouterr().out


def test_cli_fictional_place_never_calls_api(cli, monkeypatch, capsys):
    def no_call(*args, **kwargs):
        raise AssertionError("The API was called for a fictional place.")

    monkeypatch.setattr(cli.requests, "get", no_call)
    status, lat, lng, name = cli.geocoding("Biringan City", "fake-key")
    assert lat == "null"
    assert "fictional" in capsys.readouterr().out


def test_cli_geocoding_url_has_philippine_area(cli, monkeypatch, fake_reply):
    sent = {}

    def fake_get(url, *args, **kwargs):
        sent["url"] = url
        return fake_reply(200, {"hits": [BALANGA]})

    monkeypatch.setattr(cli.requests, "get", fake_get)
    status, lat, lng, name = cli.geocoding("Balanga", "fake-key")
    assert (lat, lng) == (14.6760, 120.5363)
    assert "bbox=116.0%2C4.5%2C127.0%2C21.5" in sent["url"]
