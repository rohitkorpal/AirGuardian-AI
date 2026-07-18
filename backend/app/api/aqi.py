import logging
from fastapi import APIRouter, HTTPException, Query
from app.models.schemas import LiveAQIResponse, WeatherResponse, RecommendRequest, RecommendationResponse
from app.utils.weather import get_live_aqi, get_live_weather
from app.agents.state import AgentState
from app.agents.graph import agent_graph

logger = logging.getLogger("airguardian.api.aqi")
router = APIRouter(tags=["Air Quality & Weather"])

@router.get("/aqi", response_model=LiveAQIResponse)
async def get_live_aqi_endpoint(
    lat: float = Query(28.6139, description="Latitude coordinates"),
    lon: float = Query(77.2090, description="Longitude coordinates")
):
    """Retrieves live Delhi/local AQI metrics (pollutants break-down)."""
    try:
        aqi_data = await get_live_aqi(lat, lon)
        return aqi_data
    except Exception as e:
        logger.error(f"Failed to fetch live AQI: {e}")
        raise HTTPException(status_code=500, detail="Internal AQI source failure")

@router.get("/weather", response_model=WeatherResponse)
async def get_live_weather_endpoint(
    lat: float = Query(28.6139),
    lon: float = Query(77.2090)
):
    """Retrieves current weather details for local coordinates."""
    try:
        weather_data = await get_live_weather(lat, lon)
        return weather_data
    except Exception as e:
        logger.error(f"Failed to fetch live weather: {e}")
        raise HTTPException(status_code=500, detail="Internal weather source failure")

@router.post("/recommend", response_model=RecommendationResponse)
async def get_health_recommendations(req: RecommendRequest):
    """
    Submits user profile inputs and coordinates to evaluate Health Risk Score
    and receive customized action list advisories via LangGraph agent flow.
    """
    try:
        # Prepare inputs to match the AgentState schema
        initial_state = {
            "messages": [],
            "location": {"lat": req.lat, "lon": req.lon},
            "user_profile": {
                "age": req.age,
                "gender": req.gender,
                "is_asthmatic": req.is_asthmatic,
                "has_copd": req.has_copd,
                "is_pregnant": req.is_pregnant,
                "outdoor_activity_level": req.outdoor_activity_level,
                "exercise_habits": req.exercise_habits
            },
            "aqi_data": None,
            "weather_data": None,
            "risk_score": None,
            "search_context": [],
            "emergency_triggered": False,
            "emergency_instructions": None,
            "nearby_hospitals": [],
            "recommendations": None,
            "final_response": None
        }
        
        # Execute LangGraph state compilation
        # Since it runs nodes asynchronously, we run using the compiled graph
        result = await agent_graph.ainvoke(initial_state)
        
        recs = result.get("recommendations")
        if not recs:
            raise HTTPException(status_code=500, detail="Recommendation compilation engine yielded empty advice.")
            
        return recs
    except Exception as e:
        logger.error(f"Error in recommendation pipeline: {e}")
        raise HTTPException(status_code=500, detail=f"Recommendation pipeline error: {str(e)}")
