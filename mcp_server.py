import httpx
import json
from datetime import datetime
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("My MCP App")


@mcp.tool()
def get_current_time(timezone: str = "UTC") -> str:
    """Get the current date and time. Optionally specify a timezone name."""
    now = datetime.utcnow()
    return f"Current UTC time: {now.strftime('%Y-%m-%d %H:%M:%S')} (timezone requested: {timezone})"


@mcp.tool()
def calculate(expression: str) -> str:
    """Safely evaluate a mathematical expression. Example: '2 + 2 * 10'"""
    allowed = set("0123456789+-*/(). ")
    if not all(c in allowed for c in expression):
        return "Error: only basic math operators allowed (+, -, *, /, parentheses, numbers)"
    try:
        result = eval(expression, {"__builtins__": {}})  # noqa: S307
        return f"{expression} = {result}"
    except Exception as e:
        return f"Error evaluating expression: {e}"


@mcp.tool()
def get_weather(city: str) -> str:
    """Get current weather for a city using the Open-Meteo free API (no key required)."""
    try:
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1"
        geo = httpx.get(geo_url, timeout=10).json()
        if not geo.get("results"):
            return f"City '{city}' not found."
        loc = geo["results"][0]
        lat, lon, name = loc["latitude"], loc["longitude"], loc["name"]
        weather_url = (
            f"https://api.open-meteo.com/v1/forecast"
            f"?latitude={lat}&longitude={lon}"
            f"&current=temperature_2m,weathercode,windspeed_10m"
            f"&temperature_unit=celsius"
        )
        w = httpx.get(weather_url, timeout=10).json()
        current = w["current"]
        temp = current["temperature_2m"]
        wind = current["windspeed_10m"]
        code = current["weathercode"]
        condition = _weather_code(code)
        return f"{name}: {temp}°C, {condition}, wind {wind} km/h"
    except Exception as e:
        return f"Weather fetch error: {e}"


def _weather_code(code: int) -> str:
    codes = {
        0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
        45: "Foggy", 48: "Icy fog", 51: "Light drizzle", 53: "Drizzle",
        61: "Light rain", 63: "Rain", 65: "Heavy rain",
        71: "Light snow", 73: "Snow", 75: "Heavy snow",
        80: "Light showers", 81: "Showers", 82: "Heavy showers",
        95: "Thunderstorm", 99: "Thunderstorm with hail",
    }
    return codes.get(code, f"Weather code {code}")


@mcp.tool()
def word_count(text: str) -> str:
    """Count words, characters, and sentences in a piece of text."""
    words = len(text.split())
    chars = len(text)
    chars_no_spaces = len(text.replace(" ", ""))
    sentences = text.count(".") + text.count("!") + text.count("?")
    return json.dumps({
        "words": words,
        "characters": chars,
        "characters_no_spaces": chars_no_spaces,
        "sentences": sentences,
    }, indent=2)


if __name__ == "__main__":
    mcp.run(transport="stdio")
