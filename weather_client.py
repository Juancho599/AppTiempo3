import requests

API_URL = "https://api.openweathermap.org/data/2.5/weather"


def fetch_weather(city, api_key):
    params = {
        "q": city,
        "appid": api_key,
        "units": "metric",
        "lang": "es",
    }

    response = requests.get(API_URL, params=params, timeout=10)

    if response.status_code != 200:
        try:
            message = response.json().get("message", "API error")
        except ValueError:
            message = "API error"
        raise RuntimeError(message)

    return response.json()
