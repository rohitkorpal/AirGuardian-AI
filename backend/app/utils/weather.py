import os
import httpx
import logging
from datetime import datetime
from typing import Dict, Any, Tuple
from dotenv import load_dotenv

load_dotenv(override=True)
logger = logging.getLogger("airguardian.utils.weather")

WAQI_API_KEY = os.getenv("WAQI_API_KEY")
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

# Standard coordinates for Connaught Place, Delhi (Center)
DELHI_LAT = 28.6139
DELHI_LON = 77.2090

async def get_live_aqi(lat: float, lon: float) -> Dict[str, Any]:
    """
    Fetches real-time AQI data from World Air Quality Index (WAQI) API.
    If WAQI_API_KEY is not provided, returns mock data for Delhi.
    """
    load_dotenv(override=True)
    waqi_key = os.getenv("WAQI_API_KEY")
    if waqi_key:
        try:
            url = f"https://api.waqi.info/feed/geo:{lat};{lon}/?token={waqi_key}"
            async with httpx.AsyncClient() as client:
                response = await client.get(url, timeout=10.0)
                if response.status_code == 200:
                    res_data = response.json()
                    if res_data.get("status") == "ok":
                        data = res_data["data"]
                        aqi = data.get("aqi", 0.0)
                        iaqi = data.get("iaqi", {})
                        
                        # Extract pollutants (standardizing to floats)
                        pollutants = {
                            "pm25": float(iaqi.get("pm25", {}).get("v", 0.0)),
                            "pm10": float(iaqi.get("pm10", {}).get("v", 0.0)),
                            "o3": float(iaqi.get("o3", {}).get("v", 0.0)),
                            "no2": float(iaqi.get("no2", {}).get("v", 0.0)),
                            "co": float(iaqi.get("co", {}).get("v", 0.0)),
                            "so2": float(iaqi.get("so2", {}).get("v", 0.0))
                        }
                        
                        primary = data.get("dominentpol", "pm25")
                        
                        result = {
                            "station_name": data.get("city", {}).get("name", "Delhi Station"),
                            "aqi": float(aqi),
                            "primary_pollutant": primary,
                            "pollutants": pollutants,
                            "status": "Success",
                            "timestamp": datetime.now(),
                            "location": {"lat": lat, "lon": lon}
                        }
                        try:
                            from app.elastic.connection import get_elasticsearch_client
                            es = get_elasticsearch_client()
                            aqi_doc = {
                                "location": {"lat": lat, "lon": lon},
                                "station_name": result["station_name"],
                                "aqi": result["aqi"],
                                "pm25": pollutants.get("pm25", 0.0),
                                "pm10": pollutants.get("pm10", 0.0),
                                "o3": pollutants.get("o3", 0.0),
                                "no2": pollutants.get("no2", 0.0),
                                "co": pollutants.get("co", 0.0),
                                "so2": pollutants.get("so2", 0.0),
                                "timestamp": result["timestamp"]
                            }
                            es.index(index="aqi_index", document=aqi_doc)
                        except Exception as ex:
                            logger.warning(f"Failed to log live AQI to index: {ex}")
                        return result
        except Exception as e:
            logger.warning(f"Error fetching live AQI from WAQI: {e}. Falling back to mock data.")

    # Return realistic mock AQI data for Delhi (high baseline values)
    logger.info("Serving mock live AQI data for Delhi coordinates.")
    result = {
        "station_name": "Connaught Place, New Delhi (CPCB - Mock Feed)",
        "aqi": 285.0, # Typical high-moderate Delhi AQI
        "primary_pollutant": "pm25",
        "pollutants": {
            "pm25": 185.0,
            "pm10": 260.0,
            "o3": 35.0,
            "no2": 45.0,
            "co": 1.8,
            "so2": 12.0
        },
        "status": "Mocked",
        "timestamp": datetime.now(),
        "location": {"lat": lat, "lon": lon}
    }
    try:
        from app.elastic.connection import get_elasticsearch_client
        es = get_elasticsearch_client()
        aqi_doc = {
            "location": {"lat": lat, "lon": lon},
            "station_name": result["station_name"],
            "aqi": result["aqi"],
            "pm25": result["pollutants"]["pm25"],
            "pm10": result["pollutants"]["pm10"],
            "o3": result["pollutants"]["o3"],
            "no2": result["pollutants"]["no2"],
            "co": result["pollutants"]["co"],
            "so2": result["pollutants"]["so2"],
            "timestamp": result["timestamp"]
        }
        es.index(index="aqi_index", document=aqi_doc)
    except Exception as ex:
        logger.warning(f"Failed to log mock AQI to index: {ex}")
    return result

async def get_live_weather(lat: float, lon: float) -> Dict[str, Any]:
    """
    Fetches real-time weather from OpenWeatherMap API.
    If API key is missing, returns mock weather matching current Delhi season.
    """
    load_dotenv(override=True)
    owm_key = os.getenv("OPENWEATHER_API_KEY")
    if owm_key:
        try:
            url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={owm_key}&units=metric"
            async with httpx.AsyncClient() as client:
                response = await client.get(url, timeout=10.0)
                if response.status_code == 200:
                    data = response.json()
                    result = {
                        "temp": float(data.get("main", {}).get("temp", 30.0)),
                        "humidity": float(data.get("main", {}).get("humidity", 65.0)),
                        "wind_speed": float(data.get("wind", {}).get("speed", 2.5)),
                        "description": data.get("weather", [{}])[0].get("description", "Haze"),
                        "timestamp": datetime.now()
                    }
                    try:
                        from app.elastic.connection import get_elasticsearch_client
                        es = get_elasticsearch_client()
                        weather_doc = {
                            "timestamp": result["timestamp"],
                            "temp": result["temp"],
                            "humidity": result["humidity"],
                            "wind_speed": result["wind_speed"],
                            "description": result["description"]
                        }
                        es.index(index="weather_index", document=weather_doc)
                    except Exception as ex:
                        logger.warning(f"Failed to log live weather to index: {ex}")
                    return result
        except Exception as e:
            logger.warning(f"Error fetching weather from OpenWeather: {e}. Falling back to mock weather.")

    # Realistic Delhi weather fallback
    logger.info("Serving mock weather data.")
    result = {
        "temp": 32.5,
        "humidity": 60.0,
        "wind_speed": 2.2,
        "description": "Widespread Haze",
        "timestamp": datetime.now()
    }
    try:
        from app.elastic.connection import get_elasticsearch_client
        es = get_elasticsearch_client()
        weather_doc = {
            "timestamp": result["timestamp"],
            "temp": result["temp"],
            "humidity": result["humidity"],
            "wind_speed": result["wind_speed"],
            "description": result["description"]
        }
        es.index(index="weather_index", document=weather_doc)
    except Exception as ex:
        logger.warning(f"Failed to log mock weather to index: {ex}")
    return result
