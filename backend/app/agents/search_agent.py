import logging
from app.agents.state import AgentState
from app.elastic.connection import get_elasticsearch_client
from app.utils.embeddings import get_embedding

logger = logging.getLogger("airguardian.agents.search")

async def search_agent_node(state: AgentState) -> dict:
    """
    Queries Elasticsearch for WHO Guidelines and Delhi GRAP advisories.
    Uses the user's query vector to run a hybrid search.
    Modifies state: search_context.
    """
    logger.info("Running Elasticsearch Search Agent...")
    
    messages = state.get("messages", [])
    if not messages:
        return {"search_context": []}
        
    latest_query = messages[-1].content
    
    es = get_elasticsearch_client()
    search_context = []
    
    try:
        # Generate query embedding
        query_vector = get_embedding(latest_query)
        
        # 1. Search guidelines_index (WHO / GRAP)
        # Using hybrid kNN + Match search structure
        knn_query = {
            "field": "content_vector",
            "query_vector": query_vector,
            "k": 3,
            "num_candidates": 10
        }
        
        text_query = {
            "bool": {
                "should": [
                    {"match": {"content": {"query": latest_query, "boost": 1.0}}},
                    {"match": {"title": {"query": latest_query, "boost": 1.5}}}
                ]
            }
        }
        
        res = es.search(
            index="guidelines_index",
            query=text_query,
            knn=knn_query,
            size=3
        )
        
        hits = res.get("hits", {}).get("hits", [])
        for hit in hits:
            source = hit.get("_source", {})
            search_context.append({
                "id": hit.get("_id"),
                "title": source.get("title"),
                "content": source.get("content"),
                "source_type": source.get("source_type"),
                "section": source.get("section"),
                "score": hit.get("_score")
            })
            
        # 2. Search faq_index for direct matches
        faq_knn = {
            "field": "question_vector",
            "query_vector": query_vector,
            "k": 2,
            "num_candidates": 5
        }
        faq_text = {
            "match": {"question": latest_query}
        }
        
        faq_res = es.search(
            index="faq_index",
            query=faq_text,
            knn=faq_knn,
            size=2
        )
        
        faq_hits = faq_res.get("hits", {}).get("hits", [])
        for hit in faq_hits:
            source = hit.get("_source", {})
            search_context.append({
                "id": hit.get("_id"),
                "title": source.get("question"),
                "content": source.get("answer"),
                "source_type": "FAQ",
                "section": source.get("category"),
                "score": hit.get("_score")
            })
            
        logger.info(f"Search Agent: Retrieved {len(search_context)} contexts from indices.")
    except Exception as e:
        logger.error(f"Search Agent error: {e}")
        
    return {
        "search_context": search_context
    }
