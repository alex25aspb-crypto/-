from flask import Flask, render_template, request

import requests

app = Flask(__name__)

API_GEO = "https://geocoding-api.open-meteo.com/v1/search"
API_WEATHER = "https://api.open-meteo.com/v1/forecast"

WEATHER_CODES = {
    0: "Ясно ☀️", 1: "В основном ясно", 2: "Переменная облачность",
    3: "Пасмурно", 45: "Туман", 48: "Изморозь",
    51: "Слабая морось", 53: "Морось", 55: "Сильная морось",
    61: "Слабый дождь", 63: "Дождь", 65: "Сильный дождь",
    66: "Ледяной дождь", 67: "Сильный ледяной дождь",
    71: "Слабый снег", 73: "Снег", 75: "Сильный снег",
    77: "Снежные зёрна", 80: "Ливень", 81: "Сильный ливень",
    82: "Очень сильный ливень", 85: "Снегопад", 86: "Сильный снегопад",
    95: "Гроза", 96: "Гроза с градом", 99: "Сильная гроза с градом",
}

@app.route("/", methods=["GET", "POST"])
def index():
    weather_text = None
    error_text = None
    city = ""

    if request.method == "POST":
        city = request.form.get("city", "").strip()
        if not city:
            error_text = "Сначала введите город!"
        else:
            try:
                geo = requests.get(API_GEO, params={
                    "name": city, "count": 1, "language": "ru"
                }, timeout=10)
                results = geo.json().get("results")
                if not results:
                    error_text = f"Город «{city}» не найден 🤷"
                else:
                    place = results[0]
                    w = requests.get(API_WEATHER, params={
                        "latitude": place["latitude"],
                        "longitude": place["longitude"],
                        "current_weather": True,
                    }, timeout=10).json()["current_weather"]
                    description = WEATHER_CODES.get(w["weathercode"], "Неизвестно")
                    weather_text = {
                        "name": place.get("name", city),
                        "country": place.get("country", ""),
                        "temp": w["temperature"],
                        "wind": w["windspeed"],
                        "desc": description,
                    }
            except Exception as e:
                error_text = f"Ошибка: {e}"

    return render_template("index.html",
                           weather=weather_text,
                           error=error_text,
                           city=city)

if __name__ == "__main__":
    app.run(debug=True)
