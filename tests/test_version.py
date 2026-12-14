"""GET /version, behind the TASKS_API_VERSION_ENDPOINT flag (#20)."""

import tomllib
from pathlib import Path

import pytest

from app.main import VERSION_FLAG, app

PYPROJECT = Path(__file__).resolve().parent.parent / "pyproject.toml"


def pyproject_version() -> str:
    with PYPROJECT.open("rb") as file:
        return tomllib.load(file)["project"]["version"]


def test_the_flag_is_named_as_the_contract_says():
    assert VERSION_FLAG == "TASKS_API_VERSION_ENDPOINT"


@pytest.mark.parametrize("value", ["1", "true", "ON", "yes", " True "])
def test_version_answers_the_pyproject_version_when_on(client, monkeypatch, value):
    monkeypatch.setenv(VERSION_FLAG, value)
    response = client.get("/version")
    assert response.status_code == 200
    assert response.json() == {"version": pyproject_version()}


def test_version_is_a_non_empty_string(client, monkeypatch):
    monkeypatch.setenv(VERSION_FLAG, "1")
    version = client.get("/version").json()["version"]
    assert isinstance(version, str)
    assert version


@pytest.mark.parametrize("value", [None, "", "0", "false", "off", "no", "enabled"])
def test_version_is_not_found_when_off(client, monkeypatch, value):
    if value is None:
        monkeypatch.delenv(VERSION_FLAG, raising=False)
    else:
        monkeypatch.setenv(VERSION_FLAG, value)
    response = client.get("/version")
    assert response.status_code == 404
    assert response.json() == {"detail": "Not Found"}


def test_flag_off_answers_as_an_unknown_path_does(client, monkeypatch):
    monkeypatch.delenv(VERSION_FLAG, raising=False)
    unknown = client.get("/no-such-path")
    response = client.get("/version")
    assert (response.status_code, response.json()) == (unknown.status_code, unknown.json())


@pytest.mark.parametrize("value", [None, "1"])
def test_health_is_unchanged_with_the_flag_off_and_on(client, monkeypatch, value):
    if value is None:
        monkeypatch.delenv(VERSION_FLAG, raising=False)
    else:
        monkeypatch.setenv(VERSION_FLAG, value)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_openapi_declares_version_with_the_version_schema():
    schema = app.openapi()
    response = schema["paths"]["/version"]["get"]["responses"]["200"]
    assert response["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/Version"
    }
    version = schema["components"]["schemas"]["Version"]
    assert version["required"] == ["version"]
    assert version["properties"]["version"]["type"] == "string"
