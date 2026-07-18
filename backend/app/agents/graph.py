import logging
from langgraph.graph import StateGraph, END
from app.agents.state import AgentState
from app.agents.aqi_agent import aqi_agent_node
from app.agents.health_agent import health_agent_node
from app.agents.search_agent import search_agent_node
from app.agents.emergency_agent import emergency_agent_node
from app.agents.recommendation_agent import recommendation_agent_node

logger = logging.getLogger("airguardian.agents.graph")

def input_router_node(state: AgentState):
    """
    Decides routing based on input parameters.
    If location is missing or it's a generic chat request, routes to search.
    Otherwise, starts the full AQI/Health assessment pipeline.
    """
    logger.info("Routing query through Agent Graph...")
    # This is a router node. In LangGraph v1, we can model this as the entry point 
    # that conditionally links to subsequent nodes.
    return state

def build_agent_graph():
    """Compiles the LangGraph state workflow."""
    workflow = StateGraph(AgentState)
    
    # Register all nodes
    workflow.add_node("aqi_intelligence", aqi_agent_node)
    workflow.add_node("health_risk", health_agent_node)
    workflow.add_node("emergency_checks", emergency_agent_node)
    workflow.add_node("search_kb", search_agent_node)
    workflow.add_node("compile_recommendations", recommendation_agent_node)
    
    # Establish execution flows
    # Entrypoint starts with fetching live AQI and Weather
    workflow.set_entry_point("aqi_intelligence")
    
    # 1. Fetch AQI -> Evaluate Health Risk
    workflow.add_edge("aqi_intelligence", "health_risk")
    
    # 2. Risk Evaluated -> Run Emergency Checks (hospitals lookup + alerts)
    workflow.add_edge("health_risk", "emergency_checks")
    
    # 3. Emergency Checks complete -> Query KB (guidelines, FAQs)
    workflow.add_edge("emergency_checks", "search_kb")
    
    # 4. Search results ready -> Compile final recommendations using LLM
    workflow.add_edge("search_kb", "compile_recommendations")
    
    # 5. Compile Recommendations -> End graph execution
    workflow.add_edge("compile_recommendations", END)
    
    return workflow.compile()

# Single compilation instance
agent_graph = build_agent_graph()
