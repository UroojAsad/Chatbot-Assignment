import os
from fastapi import HTTPException, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from dotenv import load_dotenv
from pathlib import Path

# Try multiple ways to load .env
load_dotenv()  # Default way

# Also try explicit path
env_path = Path(__file__).parent / '.env'
load_dotenv(dotenv_path=env_path)

# Get token with fallback
SECRET_TOKEN = os.getenv("SECRET_TOKEN") or "assignment_123"

print("=" * 50)
print(f"🔑 Using SECRET_TOKEN: '{SECRET_TOKEN}'")
print("=" * 50)

security = HTTPBearer()

def verify_token(credentials: HTTPAuthorizationCredentials = Security(security)):
    token = credentials.credentials
    
    if token != SECRET_TOKEN:
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication token",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    return token