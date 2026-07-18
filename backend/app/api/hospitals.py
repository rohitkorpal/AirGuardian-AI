import logging
from fastapi import APIRouter, Query, HTTPException
from typing import List
from app.models.schemas import HospitalResponse
from app.agents.emergency_agent import run_geospatial_hospital_search

logger = logging.getLogger("airguardian.api.hospitals")
router = APIRouter(tags=["Hospitals & Clinics"])

@router.get("/hospitals", response_model=List[HospitalResponse])
async def get_nearby_hospitals(
    lat: float = Query(28.6139, description="User latitude"),
    lon: float = Query(77.2090, description="User longitude"),
    radius_km: float = Query(5.0, description="Radius filter in kilometers")
):
    """
    Geospatial Search: Retrieves the nearest medical hospitals 
    and clinics in Delhi, sorted by absolute distance.
    """
    try:
        hospitals = run_geospatial_hospital_search(lat, lon, radius_km=radius_km)
        return hospitals
    except Exception as e:
        logger.error(f"Error fetching hospitals: {e}")
        raise HTTPException(status_code=500, detail="Geospatial hospitals search failure")
