import os
import requests
from openai import OpenAI
from twilio.rest import Client
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.environ["OPENAI_API_KEY"]
TWILIO_ACCOUNT_SID = os.environ["TWILIO_ACCOUNT_SID"]
TWILIO_AUTH_TOKEN = os.environ["TWILIO_AUTH_TOKEN"]
TWILIO_WHATSAPP_FROM = os.environ["TWILIO_WHATSAPP_FROM"]
MY_WHATSAPP_NUMBER = os.environ["MY_WHATSAPP_NUMBER"]

LATITUDE = os.getenv("LATITUDE", "40.7128")
LONGITUDE = os.getenv("LONGITUDE", "-74.0060")
CITY_NAME = os.getenv("CITY_NAME", "New York")

WMO_CODES = {
    0: "clear sky", 1: "mainly clear", 2: "partly cloudy", 3: "overcast",
    45: "fog", 48: "freezing fog",
    51: "light drizzle", 53: "drizzle", 55: "heavy drizzle",
    61: "light rain", 63: "rain", 65: "heavy rain",
    71: "light snow", 73: "snow", 75: "heavy snow",
    80: "light showers", 81: "showers", 82: "heavy showers",
    95: "thunderstorm", 96: "thunderstorm w/ hail", 99: "severe thunderstorm",
}


def get_weather() -> dict:
    """Fetch today's weather from Open-Meteo (free, no API key)."""
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "daily": "temperature_2m_max,temperature_2m_min,apparent_temperature_max,apparent_temperature_min,precipitation_probability_max,weathercode,windspeed_10m_max,uv_index_max",
        "temperature_unit": "celsius",
        "windspeed_unit": "kmh",
        "timezone": "America/New_York",
        "forecast_days": 1,
    }
    resp = requests.get(url, params=params, timeout=10)
    resp.raise_for_status()
    daily = resp.json()["daily"]

    weather_code = daily["weathercode"][0]

    return {
        "city": CITY_NAME,
        "high": round(daily["temperature_2m_max"][0]),
        "low": round(daily["temperature_2m_min"][0]),
        "feels_like_high": round(daily["apparent_temperature_max"][0]),
        "feels_like_low": round(daily["apparent_temperature_min"][0]),
        "condition": WMO_CODES.get(weather_code, f"code {weather_code}"),
        "rain_chance": daily["precipitation_probability_max"][0],
        "max_wind": round(daily["windspeed_10m_max"][0]),
        "uv_index": round(daily["uv_index_max"][0]),
    }


def generate_outfit_message(weather: dict) -> str:
    """Ask ChatGPT what to wear based on today's weather."""
    client = OpenAI(api_key=OPENAI_API_KEY)

    prompt = f"""You're texting Gila what to wear today.

Here's today's weather for {weather['city']}:
- High: {weather['high']}°C / Low: {weather['low']}°C
- Feels like: {weather['feels_like_high']}°C high, {weather['feels_like_low']}°C low
- Conditions: {weather['condition']}
- Chance of rain: {weather['rain_chance']}%
- Wind: up to {weather['max_wind']} km/h
- UV index: {weather['uv_index']}

Write a short WhatsApp message (2-4 sentences) telling Gila what to wear today. \
Start with "Good morning Gila!" then give a quick weather summary in Celsius and the outfit recommendation. \
Be specific about clothing items. Keep the tone natural and straightforward — no excessive emojis, \
no over-the-top enthusiasm, no "stay fab" type stuff. Just be normal."""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=200,
        temperature=0.9,
    )

    return response.choices[0].message.content.strip()


def send_whatsapp(message: str) -> None:
    """Send a WhatsApp message via Twilio."""
    client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
    client.messages.create(
        body=message,
        from_=TWILIO_WHATSAPP_FROM,
        to=MY_WHATSAPP_NUMBER,
    )


def main():
    print("Fetching weather...")
    weather = get_weather()
    print(f"Weather: {weather['high']}°C high, {weather['low']}°C low — {weather['condition']}")

    print("Generating outfit recommendation...")
    message = generate_outfit_message(weather)
    print(f"Message:\n{message}\n")

    print("Sending WhatsApp message...")
    send_whatsapp(message)
    print("Sent!")


if __name__ == "__main__":
    main()
