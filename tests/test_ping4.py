"""GET /ping4, behind the FEATURE_PING4 environment flag (#18)."""

import pytest

FLAG = "FEATURE_PING4"
NOT_FOUND = {"detail": "Not Found"}


@pytest.mark.parametrize("value", ["1", "true", "TRUE", "yes", "Yes"])
def test_ping4_answers_ok_with_the_flag_on(client, monkeypatch, value):
    monkeypatch.setenv(FLAG, value)
    response = client.get("/ping4")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ping4_is_not_found_with_the_flag_unset(client, monkeypatch):
    monkeypatch.delenv(FLAG, raising=False)
    response = client.get("/ping4")
    assert response.status_code == 404
    assert response.json() == NOT_FOUND


@pytest.mark.parametrize("value", ["0", "false", "", "on", "2"])
def test_ping4_is_not_found_with_the_flag_off(client, monkeypatch, value):
    monkeypatch.setenv(FLAG, value)
    response = client.get("/ping4")
    assert response.status_code == 404
    assert response.json() == NOT_FOUND


def test_ping4_off_looks_like_an_unknown_path(client, monkeypatch):
    monkeypatch.delenv(FLAG, raising=False)
    unknown = client.get("/no-such-path")
    response = client.get("/ping4")
    assert (response.status_code, response.json()) == (unknown.status_code, unknown.json())
