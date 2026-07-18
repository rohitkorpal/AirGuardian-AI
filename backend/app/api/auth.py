import logging
from datetime import datetime, timedelta
from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer
from app.models.schemas import UserRegister, UserLogin, Token, UserProfile
from app.elastic.connection import get_elasticsearch_client
from app.utils.auth_helpers import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)

logger = logging.getLogger("airguardian.api.auth")
router = APIRouter(prefix="/auth", tags=["Authentication"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login-form-url") # for Swagger docs

def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    """Dependency that extracts user profile using JWT authorization header."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    payload = decode_access_token(token)
    if payload is None or "sub" not in payload:
        raise credentials_exception
    
    email = payload["sub"]
    es = get_elasticsearch_client()
    
    try:
        # Query Elasticsearch user_index for user email
        query = {
            "bool": {
                "must": [{"term": {"email": email}}]
            }
        }
        
        # In case the user index doesn't exist yet, we check
        if not es.indices.exists(index="user_index"):
            raise credentials_exception
            
        res = es.search(index="user_index", query=query, size=1)
        hits = res.get("hits", {}).get("hits", [])
        if not hits:
            raise credentials_exception
            
        user_doc = hits[0]["_source"]
        user_doc["id"] = hits[0]["_id"]
        return user_doc
    except Exception as e:
        logger.error(f"Error fetching current user: {e}")
        raise credentials_exception

@router.post("/register", response_model=UserProfile)
async def register(user_in: UserRegister):
    """Creates a new user profile document in Elasticsearch."""
    es = get_elasticsearch_client()
    
    # 1. Check if user index exists
    if not es.indices.exists(index="user_index"):
        es.indices.create(index="user_index")
        
    # 2. Check if email already registered
    query = {
        "bool": {
            "must": [{"term": {"email": user_in.email}}]
        }
    }
    
    try:
        res = es.search(index="user_index", query=query, size=1)
        hits = res.get("hits", {}).get("hits", [])
        if hits:
            raise HTTPException(
                status_code=400,
                detail="User with this email already registered"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.warning(f"Registration check failed: {e}. Index might be empty.")

    # 3. Create document
    pw_hash = hash_password(user_in.password)
    
    user_doc = {
        "email": user_in.email,
        "password_hash": pw_hash,
        "name": user_in.name,
        "age": user_in.age,
        "gender": user_in.gender,
        "is_asthmatic": user_in.is_asthmatic,
        "has_copd": user_in.has_copd,
        "is_pregnant": user_in.is_pregnant,
        "outdoor_activity_level": user_in.outdoor_activity_level,
        "exercise_habits": user_in.exercise_habits,
        "role": "User",
        "created_at": datetime.now().isoformat()
    }
    
    try:
        indexing_res = es.index(index="user_index", document=user_doc)
        user_doc["id"] = indexing_res["_id"]
        return user_doc
    except Exception as e:
        logger.error(f"Registration failed: {e}")
        raise HTTPException(status_code=500, detail="Database write failure during registration")

@router.post("/login", response_model=Token)
async def login(credentials: UserLogin):
    """Verifies credentials and returns access token."""
    es = get_elasticsearch_client()
    
    if not es.indices.exists(index="user_index"):
        raise HTTPException(status_code=400, detail="Incorrect email or password")
        
    query = {
        "bool": {
            "must": [{"term": {"email": credentials.email}}]
        }
    }
    
    try:
        res = es.search(index="user_index", query=query, size=1)
        hits = res.get("hits", {}).get("hits", [])
        if not hits:
            raise HTTPException(status_code=400, detail="Incorrect email or password")
            
        user_doc = hits[0]["_source"]
        if not verify_password(credentials.password, user_doc["password_hash"]):
            raise HTTPException(status_code=400, detail="Incorrect email or password")
            
        # Create token
        access_token = create_access_token(data={"sub": user_doc["email"]})
        return {"access_token": access_token, "token_type": "bearer"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login failed: {e}")
        raise HTTPException(status_code=500, detail="Database read failure during authentication")

@router.get("/me", response_model=UserProfile)
async def get_me(current_user: dict = Depends(get_current_user)):
    """Retrieves current authenticated user's profile."""
    # Ensure role is set
    current_user.setdefault("role", "User")
    return current_user
