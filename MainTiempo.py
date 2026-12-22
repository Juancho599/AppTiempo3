import os

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

from services import parse_weather_data
from weather_client import fetch_weather

# Carga el archivo .env en desarrollo local. En el servidor (systemd/Podman)
# la API_KEY llega como variable de entorno y esto no hace nada.
load_dotenv()

app = Flask(__name__)


@app.route("/health")
def health():
    """Endpoint usado por Jenkins y systemd para validar el despliegue."""
    return jsonify(status="ok"), 200


@app.route("/", methods=["GET", "POST"])
def index():
    clima = None
    error = None

    if request.method == "POST":
        ciudad = request.form.get("ciudad", "").strip()
        api_key = os.environ.get("API_KEY")

        if not api_key:
            error = "El servidor no tiene configurada la API key."
        elif not ciudad:
            error = "Ingresá el nombre de una ciudad."
        else:
            try:
                clima = parse_weather_data(fetch_weather(ciudad, api_key))
            except (RuntimeError, requests.RequestException,
                    KeyError, IndexError):
                error = ("No se pudo obtener el clima. "
                         "Verifica el nombre de la ciudad o tu API key.")

    return render_template("index.html", clima=clima, error=error)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
