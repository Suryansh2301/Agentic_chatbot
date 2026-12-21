
import requests
from langchain_core.tools import tool

# tool for getting weather information
@tool
def get_weather(location: str) -> str:
    """
    Get current weather and a 3-day forecast for a city.
    Use this tool when users ask about weather, temperature,
    rain, humidity, or forecasts.
    """

    try:
        # Find city coordinates
        geo_url = "https://geocoding-api.open-meteo.com/v1/search"

        geo_response = requests.get(geo_url,
            params={
                "name": location,
                "count": 1,
                "language": "en",
                "format": "json"
            },timeout=15)
        
        geo_response.raise_for_status()
        places = geo_response.json().get("results", [])

        if not places:
            return f"Location not found: {location}"

        place = places[0]
        latitude = place["latitude"]
        longitude = place["longitude"]

        # Fetch current weather and daily forecast
        weather_url = "https://api.open-meteo.com/v1/forecast"

        weather_response = requests.get(
            weather_url,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": (
                    "temperature_2m,relative_humidity_2m,"
                    "apparent_temperature,is_day,precipitation,"
                    "weather_code,wind_speed_10m"
                ),
                "daily": (
                    "weather_code,temperature_2m_max,"
                    "temperature_2m_min,precipitation_probability_max"
                ),
                "forecast_days": 3,
                "timezone": "auto"
            },
            timeout=15
        )
        weather_response.raise_for_status()

        data = weather_response.json()
        current = data["current"]
        daily = data["daily"]

        weather_codes = {
            0: "Clear sky",
            1: "Mainly clear",
            2: "Partly cloudy",
            3: "Overcast",
            45: "Fog",
            48: "Depositing rime fog",
            51: "Light drizzle",
            53: "Moderate drizzle",
            55: "Dense drizzle",
            61: "Slight rain",
            63: "Moderate rain",
            65: "Heavy rain",
            71: "Slight snowfall",
            73: "Moderate snowfall",
            75: "Heavy snowfall",
            80: "Rain showers",
            81: "Moderate rain showers",
            82: "Violent rain showers",
            95: "Thunderstorm"
        }

        condition = weather_codes.get(
            current["weather_code"], "Unknown"
        )

        result = f"""
                Weather report for {place['name']}, {place.get('country', '')}

                CURRENT WEATHER
                Temperature: {current['temperature_2m']} °C
                Feels like: {current['apparent_temperature']} °C
                Condition: {condition}
                Humidity: {current['relative_humidity_2m']}%
                Wind speed: {current['wind_speed_10m']} km/h
                Precipitation: {current['precipitation']} mm

                3-DAY FORECAST
                """

        for i, date in enumerate(daily["time"]):
            code = daily["weather_code"][i]
            description = weather_codes.get(code, "Unknown")

            result += f"""
                    Date: {date}
                    Condition: {description}
                    Maximum temperature: {daily['temperature_2m_max'][i]} °C
                    Minimum temperature: {daily['temperature_2m_min'][i]} °C
                    Rain probability: {daily['precipitation_probability_max'][i]}%
                    """

        return result

    except requests.RequestException as e:
        return f"Weather service error: {str(e)}"
    except (KeyError, IndexError, TypeError, ValueError) as e:
        return f"Could not process weather data: {str(e)}"


# tool for searching Wikipedia articles
@tool
def search_wikipedia(query: str) -> str:
    """
    Search Wikipedia and retrieve article summaries.
    Use for definitions, people, places, history,
    science, technology, and general knowledge.
    """

    try:
        url = "https://en.wikipedia.org/w/api.php"

        headers = {
            "User-Agent": "LangGraphChatbot/1.0 (educational project)"
        }

        # Search for relevant Wikipedia pages
        search_response = requests.get(url,
            params={
                "action": "query",
                "list": "search",
                "srsearch": query,
                "format": "json"
            },
            headers=headers,
            timeout=15
        )
        search_response.raise_for_status()
        results = search_response.json()["query"]["search"]

        if not results:
            return f"No Wikipedia articles found for: {query}"

        output = []

        for item in results[:3]:
            title = item["title"]

            # Get article summary
            summary_response = requests.get(
                url,
                params={
                    "action": "query",
                    "prop": "extracts",
                    "exintro": True,
                    "explaintext": True,
                    "titles": title,
                    "format": "json"
                },
                headers=headers,
                timeout=15
            )
            summary_response.raise_for_status()

            pages = summary_response.json()["query"]["pages"]

            page = next(iter(pages.values()))
            summary = page.get("extract", "Summary unavailable")

            output.append(
                f"Title: {title}\n"
                f"Summary: {summary[:800]}\n"
                f"Link: https://en.wikipedia.org/wiki/"
                f"{title.replace(' ', '_')}"
            )

        return "\n\n".join(output)

    except requests.RequestException as e:
        return f"Wikipedia service error: {str(e)}"
    except (KeyError, IndexError, TypeError, ValueError) as e:
        return f"Could not process Wikipedia data: {str(e)}"
