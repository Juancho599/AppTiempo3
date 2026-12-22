import pytest

import weather_client


class FakeResponse:
    def __init__(self, status_code, payload=None, json_error=False):
        self.status_code = status_code
        self._payload = payload
        self._json_error = json_error

    def json(self):
        if self._json_error:
            raise ValueError("no es JSON")
        return self._payload


def test_fetch_weather_ok(monkeypatch):
    llamado = {}

    def fake_get(url, params, timeout):
        llamado.update(url=url, params=params, timeout=timeout)
        return FakeResponse(200, {"name": "Rosario"})

    monkeypatch.setattr(weather_client.requests, "get", fake_get)
    assert weather_client.fetch_weather("Rosario", "k")["name"] == "Rosario"
    assert llamado["params"]["appid"] == "k"
    assert llamado["timeout"] == 10


def test_fetch_weather_error_de_api(monkeypatch):
    monkeypatch.setattr(
        weather_client.requests, "get",
        lambda url, params, timeout: FakeResponse(404, {"message": "city not found"}))
    with pytest.raises(RuntimeError, match="city not found"):
        weather_client.fetch_weather("Nada", "k")


def test_fetch_weather_error_sin_json(monkeypatch):
    monkeypatch.setattr(
        weather_client.requests, "get",
        lambda url, params, timeout: FakeResponse(502, json_error=True))
    with pytest.raises(RuntimeError, match="API error"):
        weather_client.fetch_weather("Nada", "k")
