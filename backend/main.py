import logging
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from app.api.auth import router as auth_router
from app.api.aqi import router as aqi_router
from app.api.predict import router as predict_router
from app.api.chat import router as chat_router
from app.api.hospitals import router as hospitals_router
from app.elastic.ingest import run_full_ingestion

load_dotenv()

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("airguardian.main")

app = FastAPI(
    title="AirGuardian AI API",
    description="Delhi Air Quality & Public Health Companion backend service.",
    version="1.0.0"
)

# CORS configurations
origins = [
    "http://localhost:3000",
    "http://localhost:3001",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:3001"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    """Initializes Elasticsearch schema maps and runs bulk ingestion."""
    logger.info("Initializing application startup sequence...")
    try:
        # Run database setup & ingestion of CSVs and documents
        run_full_ingestion()
        logger.info("Startup databases indexed successfully.")
    except Exception as e:
        logger.error(f"Failed to perform start-up ingestion: {e}")

@app.get("/")
async def root_health_check():
    """Service status health check."""
    return {
        "status": "Healthy",
        "service": "AirGuardian AI Backend",
        "timestamp": os.getenv("CURRENT_TIME", "2026-07-18")
    }

# Register routing blocks
app.include_router(auth_router, prefix="/api")
app.include_router(aqi_router, prefix="/api")
app.include_router(predict_router, prefix="/api")
app.include_router(chat_router, prefix="/api")
app.include_router(hospitals_router, prefix="/api")
