# GilaWeather

A daily WhatsApp message telling you what to wear based on today's weather, powered by OpenAI.

## How it works

1. Fetches today's forecast from **OpenWeatherMap**
2. Sends the weather data to **GPT-4o-mini** which generates a casual outfit recommendation
3. Texts the recommendation to your **WhatsApp** via **Twilio**

## Setup

### 1. Get your API keys

| Service | What to do | Link |
|---------|-----------|------|
| OpenWeatherMap | Sign up, grab your free API key | https://openweathermap.org/api |
| OpenAI | Create an API key | https://platform.openai.com/api-keys |
| Twilio | Create an account, enable the WhatsApp sandbox | https://console.twilio.com |

**Twilio WhatsApp Sandbox**: In the Twilio console go to **Messaging > Try it out > Send a WhatsApp message**. Follow the instructions to join the sandbox from your phone (you'll text a code to a number). The sandbox number goes in `TWILIO_WHATSAPP_FROM`.

### 2. Configure environment

```bash
cp .env.example .env
# Fill in your keys in .env
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run it

```bash
python main.py
```

### 5. Schedule it (optional)

To run every morning at 7am, add a cron job:

```bash
crontab -e
```

```
0 7 * * * cd /path/to/GilaWeather && /path/to/python main.py
```

Or deploy as a cron job on [Render](https://render.com), [Railway](https://railway.app), or similar.
