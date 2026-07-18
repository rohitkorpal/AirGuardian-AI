import logging
from app.agents.state import AgentState
from app.utils.weather import get_live_aqi, get_live_weather

logger = logging.getLogger("airguardian.agents.aqi")

async def aqi_agent_node(state: AgentState) -> dict:
    """
    Fetches real-time AQI and weather parameters for the current state location.
    Modifies state: aqi_data, weather_data.
    """
    logger.info("Running AQI Intelligence Agent...")
    
    loc = state.get("location", {"lat": 28.6139, "lon": 77.2090})
    lat, lon = loc.get("lat"), loc.get("lon")
    
    aqi_data = await get_live_aqi(lat, lon)
    weather_data = await get_live_weather(lat, lon)
    
    logger.info(f"AQI Agent: Fetched AQI={aqi_data['aqi']} at location (lat={lat}, lon={lon})")

    # Log fetched metrics to Elasticsearch indexes for history logging
    try:
        from app.elastic.connection import get_elasticsearch_client
        es = get_elasticsearch_client()
        
        # 1. Log to aqi_index
        aqi_doc = {
            "location": {"lat": lat, "lon": lon},
            "station_name": aqi_data.get("station_name"),
            "aqi": float(aqi_data.get("aqi", 0.0)),
            "pm25": float(aqi_data.get("pollutants", {}).get("pm25", 0.0)),
            "pm10": float(aqi_data.get("pollutants", {}).get("pm10", 0.0)),
            "o3": float(aqi_data.get("pollutants", {}).get("o3", 0.0)),
            "no2": float(aqi_data.get("pollutants", {}).get("no2", 0.0)),
            "co": float(aqi_data.get("pollutants", {}).get("co", 0.0)),
            "so2": float(aqi_data.get("pollutants", {}).get("so2", 0.0)),
            "timestamp": aqi_data.get("timestamp")
        }
        es.index(index="aqi_index", document=aqi_doc)
        
        # 2. Log to weather_index
        weather_doc = {
            "timestamp": weather_data.get("timestamp"),
            "temp": float(weather_data.get("temp", 0.0)),
            "humidity": float(weather_data.get("humidity", 0.0)),
            "wind_speed": float(weather_data.get("wind_speed", 0.0)),
            "description": weather_data.get("description", "Haze")
        }
        es.index(index="weather_index", document=weather_doc)
        logger.info("Successfully logged live metrics to Elasticsearch indexes.")
    except Exception as e:
        logger.warning(f"Failed to log live metrics to Elasticsearch indexes: {e}")
    
    return {
        "aqi_data": aqi_data,
        "weather_data": weather_data
    }
