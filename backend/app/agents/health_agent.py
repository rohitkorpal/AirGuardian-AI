import logging
from app.agents.state import AgentState

logger = logging.getLogger("airguardian.agents.health")

def calculate_risk_score(profile: dict, aqi: float) -> str:
    """
    Determines user's public health risk category based on profile metrics and current AQI.
    Categories: Low, Medium, High, Critical.
    """
    if not profile:
        # Fallback to general population risk
        if aqi > 300: return "High"
        if aqi > 150: return "Medium"
        return "Low"

    age = profile.get("age", 30)
    is_vulnerable_age = age < 5 or age > 65
    is_asthmatic = profile.get("is_asthmatic", False)
    has_copd = profile.get("has_copd", False)
    is_pregnant = profile.get("is_pregnant", False)
    outdoor_activity = profile.get("outdoor_activity_level", "Medium")
    exercise = profile.get("exercise_habits", "Moderate")

    has_chronic_illness = is_asthmatic or has_copd or is_pregnant
    is_highly_sensitive = has_chronic_illness or is_vulnerable_age

    # Critical Risk Cases
    if aqi > 400:
        return "Critical"
    if aqi > 300 and is_highly_sensitive:
        return "Critical"
    if aqi > 200 and has_chronic_illness and outdoor_activity == "High":
        return "Critical"

    # High Risk Cases
    if aqi > 300:
        return "High"
    if aqi > 200 and is_highly_sensitive:
        return "High"
    if aqi > 150 and has_chronic_illness:
        return "High"
    if aqi > 100 and is_asthmatic and has_copd:
        return "High"

    # Medium Risk Cases
    if aqi > 150:
        return "Medium"
    if aqi > 100 and is_highly_sensitive:
        return "Medium"
    if aqi > 50 and has_chronic_illness:
        return "Medium"
    if aqi > 100 and (outdoor_activity == "High" or exercise == "Heavy"):
        return "Medium"

    # Low Risk Cases
    return "Low"

async def health_agent_node(state: AgentState) -> dict:
    """
    Analyzes the user health profile and computes the customized risk level.
    Modifies state: risk_score.
    """
    logger.info("Running Health Risk Agent...")
    
    profile = state.get("user_profile")
    aqi_data = state.get("aqi_data", {})
    aqi = aqi_data.get("aqi", 0.0)
    
    risk = calculate_risk_score(profile, aqi)
    logger.info(f"Health Agent: Computed risk level '{risk}' for user (AQI={aqi})")
    
    return {
        "risk_score": risk
    }
