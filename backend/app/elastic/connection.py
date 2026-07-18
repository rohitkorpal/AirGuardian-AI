import os
import logging
from elasticsearch import Elasticsearch
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("airguardian.elastic")

ELASTICSEARCH_URL = os.getenv("ELASTICSEARCH_URL")
ELASTICSEARCH_API_KEY = os.getenv("ELASTICSEARCH_API_KEY")
ELASTICSEARCH_USERNAME = os.getenv("ELASTICSEARCH_USERNAME")
ELASTICSEARCH_PASSWORD = os.getenv("ELASTICSEARCH_PASSWORD")

class MockElasticsearch:
    """Mock Elasticsearch Client for offline/fallback testing."""
    def __init__(self):
        logger.warning("Initializing Mock Elasticsearch Client. Data is stored in-memory.")
        self.indices_store = {}
        self.documents = {}

    class Indices:
        def __init__(self, outer):
            self.outer = outer

        def exists(self, index, **kwargs):
            return index in self.outer.indices_store

        def create(self, index, body=None, **kwargs):
            self.outer.indices_store[index] = body or {}
            self.outer.documents[index] = []
            logger.info(f"Mock ES: Created index '{index}'")
            return {"acknowledged": True, "index": index}

        def delete(self, index, ignore_unavailable=False, **kwargs):
            if index in self.outer.indices_store:
                del self.outer.indices_store[index]
                del self.outer.documents[index]
            return {"acknowledged": True}

    @property
    def indices(self):
        return self.Indices(self)

    def ping(self):
        return True

    def index(self, index, document, id=None, **kwargs):
        if index not in self.documents:
            self.documents[index] = []
        doc = document.copy()
        doc_id = id or f"mock_{len(self.documents[index])}"
        doc["_id"] = doc_id
        # Remove existing if overwriting
        self.documents[index] = [d for d in self.documents[index] if d.get("_id") != doc_id]
        self.documents[index].append(doc)
        return {"result": "created", "_id": doc_id, "_index": index}

    def search(self, index, query=None, knn=None, size=10, **kwargs):
        if index not in self.documents:
            return {"hits": {"total": {"value": 0}, "hits": []}}

        docs = self.documents[index]
        
        # Parse query for basic mock searches
        matches = []
        for d in docs:
            score = 1.0
            matched = True
            
            # Simple keyword matching for mock
            if query and "bool" in query:
                must = query["bool"].get("must", [])
                if isinstance(must, list):
                    for clause in must:
                        if "match" in clause:
                            for key, val in clause["match"].items():
                                if key in d and str(val).lower() not in str(d[key]).lower():
                                    matched = False
                filter_clauses = query["bool"].get("filter", [])
                if isinstance(filter_clauses, list):
                    for clause in filter_clauses:
                        if "geo_distance" in clause:
                            # Mock spatial distance filter (always passes Connaught Place center)
                            pass
            
            if matched:
                matches.append({"_source": d, "_id": d.get("_id"), "_score": score})
        
        # Sort or filter by KNN mock
        if knn and len(matches) > 0:
            # Sort by a dummy distance if vectors are present
            pass

        # Sort matches
        matches = matches[:size]
        return {
            "hits": {
                "total": {"value": len(matches), "relation": "eq"},
                "max_score": 1.0,
                "hits": matches
            }
        }

    def bulk(self, operations, **kwargs):
        # Operations is a list of dicts. We mock minimal actions.
        # Format of operations: [{'index': {'_index': 'guidelines_index', '_id': '...'}}, {document}]
        current_index = None
        count = 0
        i = 0
        while i < len(operations):
            op = operations[i]
            if "index" in op:
                current_index = op["index"]["_index"]
                doc_id = op["index"].get("_id")
                i += 1
                if i < len(operations):
                    doc = operations[i]
                    self.index(index=current_index, document=doc, id=doc_id)
                    count += 1
            i += 1
        return {"errors": False, "took": 1, "items": [{"index": {"status": 201}} for _ in range(count)]}

_client_instance = None

def get_elasticsearch_client() -> Elasticsearch | MockElasticsearch:
    """
    Connects to Elasticsearch Cloud if configuration details are present.
    Otherwise, falls back gracefully to MockElasticsearch (singleton).
    """
    global _client_instance
    if _client_instance is not None:
        return _client_instance

    if ELASTICSEARCH_URL:
        try:
            # Determine auth mechanism
            if ELASTICSEARCH_API_KEY:
                es = Elasticsearch(
                    ELASTICSEARCH_URL,
                    api_key=ELASTICSEARCH_API_KEY,
                    request_timeout=30.0
                )
            elif ELASTICSEARCH_USERNAME and ELASTICSEARCH_PASSWORD:
                es = Elasticsearch(
                    ELASTICSEARCH_URL,
                    basic_auth=(ELASTICSEARCH_USERNAME, ELASTICSEARCH_PASSWORD),
                    request_timeout=30.0
                )
            else:
                es = Elasticsearch(ELASTICSEARCH_URL, request_timeout=30.0)
            
            # Fast ping check to prevent startup blocker if offline (buffered for international SSL handshakes)
            if es.ping(request_timeout=10.0):
                logger.info(f"Connected to Elasticsearch successfully at {ELASTICSEARCH_URL}.")
                _client_instance = es
                return es
            else:
                logger.error(f"Elasticsearch ping failed at {ELASTICSEARCH_URL}. Falling back to Mock ES client.")
        except Exception as e:
            logger.error(f"Failed to connect to Elasticsearch: {e}. Falling back to Mock ES client.")
    
    # Instantiate singleton mock client
    mock_client = MockElasticsearch()
    _client_instance = mock_client
    return mock_client
