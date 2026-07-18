import logging
from fastapi import APIRouter, HTTPException, Query
from app.ml.model import get_aqi_predictor
from app.utils.weather import get_live_aqi, get_live_weather

logger = logging.getLogger("airguardian.api.predict")
router = APIRouter(tags=["AQI Machine Learning Forecasting"])

@router.get("/predict")
async def get_aqi_predictions(
    lat: float = Query(28.6139),
    lon: float = Query(77.2090)
):
    """
    Forecasting endpoint: Predicts Delhi air quality indices (AQI) 
    for the next 6 hours, 12 hours, and 24 hours using trained XGBoost.
    """
    try:
        # Fetch current conditions for prediction lag state
        aqi_data = await get_live_aqi(lat, lon)
        weather_data = await get_live_weather(lat, lon)
        
        current_aqi = aqi_data.get("aqi", 150.0)
        temp = weather_data.get("temp", 28.0)
        humidity = weather_data.get("humidity", 60.0)
        wind_speed = weather_data.get("wind_speed", 2.0)
        
        predictor = get_aqi_predictor()
        forecast = predictor.predict_forecast(current_aqi, temp, humidity, wind_speed)
        
        return {
            "current_aqi": current_aqi,
            "station": aqi_data.get("station_name"),
            "forecast": forecast,
            "inputs_used": {
                "temperature_c": temp,
                "humidity_percent": humidity,
                "wind_speed_ms": wind_speed
            }
        }
    except Exception as e:
        logger.error(f"Prediction forecast failed: {e}")
        raise HTTPException(status_code=500, detail=f"ML Forecasting error: {str(e)}")
