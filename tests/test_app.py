import json

import pytest
import requests

import MainTiempo
import app as lambda_app

CLIMA_FAKE = {
    "name": "Buenos Aires",
    "main": {"temp": 21.5, "humidity": 60},
    "wind": {"speed": 3.2},
    "weather": [{"description": "cielo claro"}],
}


@pytest.fixture
def client():
    MainTiempo.app.config["TESTING"] = True
    return MainTiempo.app.test_client()


def test_health_responde_ok(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "ok"}


def test_home_muestra_formulario(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"Consulta del Clima" in resp.data


def test_post_sin_api_key(client, monkeypatch):
    monkeypatch.delenv("API_KEY", raising=False)
    resp = client.post("/", data={"ciudad": "Buenos Aires"})
    assert b"API key" in resp.data


def test_post_ciudad_valida(client, monkeypatch):
    monkeypatch.setenv("API_KEY", "clave-de-prueba")
    monkeypatch.setattr(MainTiempo, "fetch_weather",
                        lambda ciudad, key: CLIMA_FAKE)
    resp = client.post("/", data={"ciudad": "Buenos Aires"})
    assert resp.status_code == 200
    assert b"21.5" in resp.data
    assert b"cielo claro" in resp.data


def test_post_ciudad_inexistente(client, monkeypatch):
    monkeypatch.setenv("API_KEY", "clave-de-prueba")

    def falla(ciudad, key):
        raise RuntimeError("city not found")

    monkeypatch.setattr(MainTiempo, "fetch_weather", falla)
    resp = client.post("/", data={"ciudad": "Xyzzy"})
    assert b"No se pudo obtener el clima" in resp.data


def test_post_error_de_red(client, monkeypatch):
    monkeypatch.setenv("API_KEY", "clave-de-prueba")

    def sin_red(ciudad, key):
        raise requests.ConnectionError("sin conexión")

    monkeypatch.setattr(MainTiempo, "fetch_weather", sin_red)
    resp = client.post("/", data={"ciudad": "Buenos Aires"})
    assert b"No se pudo obtener el clima" in resp.data


def test_lambda_handler_requiere_ciudad():
    resp = lambda_app.lambda_handler({}, None)
    assert resp["statusCode"] == 400


def test_lambda_handler_ok(monkeypatch):
    monkeypatch.setenv("API_KEY", "clave-de-prueba")
    monkeypatch.setattr(lambda_app, "fetch_weather",
                        lambda ciudad, key: CLIMA_FAKE)
    resp = lambda_app.lambda_handler({"city": "Buenos Aires"}, None)
    assert resp["statusCode"] == 200
    assert json.loads(resp["body"])["temperatura"] == 21.5
