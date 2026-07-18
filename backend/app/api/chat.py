import logging
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Depends, Header
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from app.models.schemas import ChatRequest, ChatResponse
from app.agents.graph import agent_graph
from app.api.auth import get_current_user
from app.elastic.connection import get_elasticsearch_client
from app.utils.auth_helpers import decode_access_token

logger = logging.getLogger("airguardian.api.chat")
router = APIRouter(tags=["AI Agent Chat RAG"])

def get_profile_from_auth_header(authorization: Optional[str] = Header(None)) -> Optional[dict]:
    """Helper that decodes user profile from Auth header silently if present (anonymous fallback)."""
    if not authorization or not authorization.startswith("Bearer "):
        return None
    token = authorization.split(" ")[1]
    payload = decode_access_token(token)
    if not payload or "sub" not in payload:
        return None
        
    email = payload["sub"]
    es = get_elasticsearch_client()
    try:
        query = {"bool": {"must": [{"term": {"email": email}}]}}
        if not es.indices.exists(index="user_index"):
            return None
        res = es.search(index="user_index", query=query, size=1)
        hits = res.get("hits", {}).get("hits", [])
        if hits:
            user_doc = hits[0]["_source"]
            user_doc["id"] = hits[0]["_id"]
            return user_doc
    except Exception as e:
        logger.warning(f"Failed to fetch profile in chat dependency: {e}")
    return None

@router.post("/chat", response_model=ChatResponse)
async def chat_interaction(
    req: ChatRequest,
    current_user: Optional[dict] = Depends(get_profile_from_auth_header)
):
    """
    Submits conversation messages to the LangGraph agent mesh.
    Operates in authenticated mode (personalized) or anonymous mode.
    """
    try:
        # Convert incoming message schemas to LangChain message formats
        langchain_messages = []
        for msg in req.messages:
            if msg.role == "user":
                langchain_messages.append(HumanMessage(content=msg.content))
            elif msg.role == "assistant":
                langchain_messages.append(AIMessage(content=msg.content))
            elif msg.role == "system":
                langchain_messages.append(SystemMessage(content=msg.content))
                
        # If user profile is not found, set default anonymous profile
        profile = current_user
        if not profile:
            profile = {
                "age": 30,
                "gender": "Other",
                "is_asthmatic": False,
                "has_copd": False,
                "is_pregnant": False,
                "outdoor_activity_level": "Medium",
                "exercise_habits": "Moderate"
            }
            
        initial_state = {
            "messages": langchain_messages,
            "location": {"lat": req.lat, "lon": req.lon},
            "user_profile": profile,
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
        
        # Execute Graph
        result = await agent_graph.ainvoke(initial_state)
        
        response_text = result.get("final_response", "I could not compile a response. Please try again.")
        sources = result.get("search_context", [])
        risk_level = result.get("risk_score")
        aqi_val = result.get("aqi_data", {}).get("aqi") if result.get("aqi_data") else None
        
        return {
            "response": response_text,
            "sources": sources,
            "risk_level": risk_level,
            "aqi": aqi_val
        }
    except Exception as e:
        logger.error(f"Chat interaction pipeline error: {e}")
        raise HTTPException(status_code=500, detail=f"Agent Chat error: {str(e)}")
