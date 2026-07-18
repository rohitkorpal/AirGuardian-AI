from typing import TypedDict, List, Dict, Any, Optional
from langchain_core.messages import BaseMessage

class AgentState(TypedDict):
    # Chat conversation history
    messages: List[BaseMessage]
    
    # Location coordinates
    location: Dict[str, float]  # {"lat": 28.6139, "lon": 77.2090}
    
    # User Profile (health inputs)
    user_profile: Optional[Dict[str, Any]]
    
    # Context fetched by AQI & Weather Agents
    aqi_data: Optional[Dict[str, Any]]
    weather_data: Optional[Dict[str, Any]]
    
    # Risk Score computed by Health Agent
    risk_score: Optional[str]  # "Low", "Medium", "High", "Critical"
    
    # Reference documents retrieved from Elasticsearch (RAG)
    search_context: List[Dict[str, Any]]
    
    # Emergency routing flags and guidelines
    emergency_triggered: bool
    emergency_instructions: Optional[str]
    nearby_hospitals: List[Dict[str, Any]]
    
    # Final recommendations object
    recommendations: Optional[Dict[str, Any]]
    
    # Final output string compiled by the LLM
    final_response: Optional[str]
