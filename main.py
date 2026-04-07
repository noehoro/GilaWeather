import os
import requests
from openai import OpenAI
from twilio.rest import Client
from dotenv import load_dotenv

load_dotenv()

OPENWEATHER_API_KEY = os.environ["OPENWEATHER_API_KEY"]
OPENAI_API_KEY = os.environ["OPENAI_API_KEY"]
TWILIO_ACCOUNT_SID = os.environ["TWILIO_ACCOUNT_SID"]
TWILIO_AUTH_TOKEN = os.environ["TWILIO_AUTH_TOKEN"]
TWILIO_WHATSAPP_FROM = os.environ["TWILIO_WHATSAPP_FROM"]  # e.g. "whatsapp:+14155238886"
MY_WHATSAPP_NUMBER = os.environ["MY_WHATSAPP_NUMBER"]  # e.g. "whatsapp:+1XXXXXXXXXX"

CITY = os.getenv("CITY", "New York,NY,US")


def get_weather() -> dict:
    """Fetch today's weather from OpenWeatherMap."""
    url = "https://api.openweathermap.org/data/2.5/forecast"
    params = {
        "q": CITY,
        "appid": OPENWEATHER_API_KEY,
        "units": "imperial",
        "cnt": 8,  # next 24 hours in 3-hour blocks
    }
    resp = requests.get(url, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()

    temps = [entry["main"]["temp"] for entry in data["list"]]
    feels = [entry["main"]["feels_like"] for entry in data["list"]]
    conditions = [entry["weather"][0]["description"] for entry in data["list"]]
    humidities = [entry["main"]["humidity"] for entry in data["list"]]
    wind_speeds = [entry["wind"]["speed"] for entry in data["list"]]

    rain_chance = any(
        entry.get("pop", 0) > 0.3 for entry in data["list"]
    )

    return {
        "city": data["city"]["name"],
        "high": round(max(temps)),
        "low": round(min(temps)),
        "feels_like_high": round(max(feels)),
        "feels_like_low": round(min(feels)),
        "conditions": list(dict.fromkeys(conditions)),  # unique, ordered
        "avg_humidity": round(sum(humidities) / len(humidities)),
        "max_wind": round(max(wind_speeds)),
        "rain_likely": rain_chance,
    }


def generate_outfit_message(weather: dict) -> str:
    """Ask ChatGPT what to wear based on today's weather."""
    client = OpenAI(api_key=OPENAI_API_KEY)

    prompt = f"""You're a helpful, casual friend texting me what to wear today.

Here's today's weather for {weather['city']}:
- High: {weather['high']}°F / Low: {weather['low']}°F
- Feels like: {weather['feels_like_high']}°F high, {weather['feels_like_low']}°F low
- Conditions: {', '.join(weather['conditions'])}
- Humidity: {weather['avg_humidity']}%
- Wind: up to {weather['max_wind']} mph
- Rain likely: {'Yes' if weather['rain_likely'] else 'No'}

Give me a short, friendly WhatsApp message (2-4 sentences) telling me what to wear today. \
Be specific about clothing items. Keep it casual and fun. \
Start with a quick weather summary then the outfit recommendation."""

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
    print(f"Weather: {weather['high']}°F high, {weather['low']}°F low — {', '.join(weather['conditions'])}")

    print("Generating outfit recommendation...")
    message = generate_outfit_message(weather)
    print(f"Message:\n{message}\n")

    print("Sending WhatsApp message...")
    send_whatsapp(message)
    print("Sent!")


if __name__ == "__main__":
    main()
