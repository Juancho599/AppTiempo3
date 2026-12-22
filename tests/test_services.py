from services import parse_weather_data


def test_parse_weather_data():
    data = {
        "name": "Córdoba",
        "main": {"temp": 30.1, "humidity": 40},
        "wind": {"speed": 5.0},
        "weather": [{"description": "algo de nubes"}],
    }
    assert parse_weather_data(data) == {
        "ciudad": "Córdoba",
        "temperatura": 30.1,
        "humedad": 40,
        "viento": 5.0,
        "descripcion": "algo de nubes",
    }
