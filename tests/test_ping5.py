"""GET /ping5, behind the FEATURE_PING5 environment flag (#19)."""

import pytest

from app.main import app

FLAG = "FEATURE_PING5"


@pytest.mark.parametrize("value", ["1", "true", "yes", " TRUE ", "Yes"])
def test_ping5_answers_ok_when_the_flag_is_on(client, monkeypatch, value):
    monkeypatch.setenv(FLAG, value)
    response = client.get("/ping5")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ping5_answers_not_found_when_the_flag_is_unset(client, monkeypatch):
    monkeypatch.delenv(FLAG, raising=False)
    response = client.get("/ping5")
    assert response.status_code == 404
    assert response.json() == {"detail": "Not Found"}


@pytest.mark.parametrize("value", ["0", "false", "no", "", "on", "2"])
def test_ping5_answers_not_found_when_the_flag_is_off(client, monkeypatch, value):
    monkeypatch.setenv(FLAG, value)
    response = client.get("/ping5")
    assert response.status_code == 404
    assert response.json() == {"detail": "Not Found"}


def test_ping5_off_matches_an_unknown_path(client, monkeypatch):
    monkeypatch.delenv(FLAG, raising=False)
    assert client.get("/ping5").json() == client.get("/no-such-path").json()


def test_ping5_refuses_other_methods(client, monkeypatch):
    # The route is always registered, so other methods answer 405, flag on or off.
    monkeypatch.delenv(FLAG, raising=False)
    assert client.post("/ping5").status_code == 405


def test_ping5_stays_out_of_the_schema_while_flagged():
    assert "/ping5" not in app.openapi()["paths"]
