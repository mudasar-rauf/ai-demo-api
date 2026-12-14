import pytest

from app.main import PING3_FLAG, app


@pytest.mark.parametrize("value", ["1", "true", "TRUE", "yes"])
def test_ping3_answers_ok_with_the_flag_on(client, monkeypatch, value):
    monkeypatch.setenv(PING3_FLAG, value)
    response = client.get("/ping3")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ping3_is_not_found_with_the_flag_unset(client, monkeypatch):
    monkeypatch.delenv(PING3_FLAG, raising=False)
    response = client.get("/ping3")
    assert response.status_code == 404
    assert response.json() == {"detail": "Not Found"}


@pytest.mark.parametrize("value", ["0", "false", "", "on-ish"])
def test_ping3_is_not_found_with_the_flag_off(client, monkeypatch, value):
    monkeypatch.setenv(PING3_FLAG, value)
    assert client.get("/ping3").status_code == 404


def test_ping3_is_not_in_the_openapi_document():
    assert "/ping3" not in app.openapi()["paths"]
