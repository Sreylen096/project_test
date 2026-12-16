
from bson import ObjectId
from bson.errors import InvalidId
from fastapi import Depends, HTTPException, Security, status
from fastapi.security import (
    HTTPAuthorizationCredentials,
    HTTPBearer,
    APIKeyHeader,
)
from app.config.mongodb import collections
from app.core.security import decode_access_token
from app.config.settings import settings
import secrets

bearer_scheme = HTTPBearer()

api_key_header = APIKeyHeader(
    name="x-api-key",
    auto_error=False
)

api_key_docs = APIKeyHeader(
    name="api-key-docs",
    auto_error=False
)

#for x-api-key
async def verify_api_key(api_key:str = Security(api_key_header)):
    if api_key is None or not secrets.compare_digest(api_key, settings.API_KEY):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API Key",
        )
    return api_key

#for api-key-docs
async def verify_api_key_docs(api_key_docs:str = Security(api_key_docs)):
    if api_key_docs is None or not secrets.compare_digest(api_key_docs, settings.API_KEY_DOC):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API Key for Docs",
        )
    return api_key_docs

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)
) -> dict:

    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired access token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_access_token(credentials.credentials)

        user_id = payload.get("sub")

        if not user_id:
            raise unauthorized

        user_id = ObjectId(user_id)

    except (ValueError, InvalidId):
        raise unauthorized from None

    user = collections("users").find_one({"_id": user_id})

    if not user:
        raise unauthorized

    return user
