import logging
from app.elastic.connection import get_elasticsearch_client

logger = logging.getLogger("airguardian.elastic.indices")

# We use 768 dimensions which matches Gemini's text-embedding-004 and sentence-transformers defaults
VECTOR_DIMS = 768

INDEX_MAPPINGS = {
    "user_index": {
        "properties": {
            "email": {"type": "keyword"},
            "password_hash": {"type": "keyword"},
            "name": {"type": "text"},
            "age": {"type": "integer"},
            "gender": {"type": "keyword"},
            "is_asthmatic": {"type": "boolean"},
            "has_copd": {"type": "boolean"},
            "is_pregnant": {"type": "boolean"},
            "outdoor_activity_level": {"type": "keyword"},
            "exercise_habits": {"type": "keyword"},
            "role": {"type": "keyword"},
            "created_at": {"type": "date"}
        }
    },
    "aqi_index": {
        "properties": {
            "location": {"type": "geo_point"},
            "station_name": {"type": "keyword"},
            "aqi": {"type": "float"},
            "pm25": {"type": "float"},
            "pm10": {"type": "float"},
            "o3": {"type": "float"},
            "no2": {"type": "float"},
            "co": {"type": "float"},
            "so2": {"type": "float"},
            "timestamp": {"type": "date"}
        }
    },
    "hospital_index": {
        "properties": {
            "name": {"type": "keyword"},
            "location": {"type": "geo_point"},
            "address": {"type": "text"},
            "contact_number": {"type": "keyword"},
            "facilities": {"type": "keyword"},
            "status": {"type": "keyword"}
        }
    },
    "guidelines_index": {
        "properties": {
            "title": {"type": "keyword"},
            "content": {"type": "text"},
            "content_vector": {
                "type": "dense_vector",
                "dims": VECTOR_DIMS,
                "index": True,
                "similarity": "cosine"
            },
            "source_type": {"type": "keyword"},
            "section": {"type": "keyword"}
        }
    },
    "faq_index": {
        "properties": {
            "question": {"type": "text"},
            "answer": {"type": "text"},
            "question_vector": {
                "type": "dense_vector",
                "dims": VECTOR_DIMS,
                "index": True,
                "similarity": "cosine"
            },
            "category": {"type": "keyword"}
        }
    },
    "historical_index": {
        "properties": {
            "timestamp": {"type": "date"},
            "aqi": {"type": "float"},
            "pm25": {"type": "float"},
            "temp": {"type": "float"},
            "humidity": {"type": "float"},
            "wind_speed": {"type": "float"}
        }
    },
    "weather_index": {
        "properties": {
            "timestamp": {"type": "date"},
            "temp": {"type": "float"},
            "humidity": {"type": "float"},
            "wind_speed": {"type": "float"},
            "description": {"type": "keyword"}
        }
    }
}

def create_all_indices(delete_existing: bool = False):
    """Initializes and configures index mappings in Elasticsearch."""
    es = get_elasticsearch_client()
    
    for index_name, mappings in INDEX_MAPPINGS.items():
        try:
            if es.indices.exists(index=index_name):
                if delete_existing:
                    logger.info(f"Deleting existing index: {index_name}")
                    es.indices.delete(index=index_name)
                else:
                    logger.info(f"Index {index_name} already exists. Skipping creation.")
                    continue
            
            body = {
                "mappings": mappings
            }
            es.indices.create(index=index_name, body=body)
            logger.info(f"Successfully created index: {index_name}")
        except Exception as e:
            if "resource_already_exists_exception" in str(e):
                logger.info(f"Index {index_name} already exists. Skipping creation.")
            else:
                logger.error(f"Error creating index {index_name}: {e}")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    create_all_indices(delete_existing=True)
