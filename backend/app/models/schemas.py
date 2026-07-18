from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

# --- Authentication Schemas ---

class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6)
    name: str = Field(..., min_length=2)
    age: int = Field(..., ge=0, le=120)
    gender: str = Field(..., pattern="^(Male|Female|Other)$")
    is_asthmatic: bool = False
    has_copd: bool = False
    is_pregnant: bool = False
    outdoor_activity_level: str = Field("Medium", pattern="^(Low|Medium|High)$")
    exercise_habits: str = Field("Moderate", pattern="^(None|Moderate|Heavy)$")

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class UserProfile(BaseModel):
    id: str
    email: EmailStr
    name: str
    age: int
    gender: str
    is_asthmatic: bool
    has_copd: bool
    is_pregnant: bool
    outdoor_activity_level: str
    exercise_habits: str
    role: str
    created_at: str

# --- AQI & Weather Schemas ---

class PollutantBreakdown(BaseModel):
    pm25: float
    pm10: float
    o3: float
    no2: float
    co: float
    so2: float

class LiveAQIResponse(BaseModel):
    station_name: str
    aqi: float
    primary_pollutant: str
    pollutants: PollutantBreakdown
    status: str
    timestamp: datetime
    location: Dict[str, float]  # {"lat": 28.6139, "lon": 77.2090}

class WeatherResponse(BaseModel):
    temp: float
    humidity: float
    wind_speed: float
    description: str
    timestamp: datetime

# --- Health Recommendations ---

class RecommendRequest(BaseModel):
    age: int
    gender: str
    is_asthmatic: bool
    has_copd: bool
    is_pregnant: bool
    outdoor_activity_level: str
    exercise_habits: str
    lat: float
    lon: float

class RecommendationResponse(BaseModel):
    risk_score: str  # Low, Medium, High, Critical
    mask_recommendation: str
    outdoor_activity_advice: str
    commute_suggestion: str
    water_intake: str
    air_purifier_recommendation: str
    indoor_activity_recommendation: str
    summary: str

# --- Search & Hospitals ---

class HospitalResponse(BaseModel):
    id: str
    name: str
    address: str
    contact_number: str
    facilities: List[str]
    distance_km: float
    location: Dict[str, float]

class GuidelineSearchResult(BaseModel):
    id: str
    title: str
    content: str
    source_type: str
    score: float

# --- Chat & AI Agent Schemas ---

class Message(BaseModel):
    role: str  # user, assistant, system
    content: str
    timestamp: Optional[datetime] = None

class ChatRequest(BaseModel):
    messages: List[Message]
    lat: Optional[float] = 28.6139  # Default Delhi
    lon: Optional[float] = 77.2090

class ChatResponse(BaseModel):
    response: str
    sources: List[Dict[str, Any]]
    risk_level: Optional[str] = None
    aqi: Optional[float] = None
