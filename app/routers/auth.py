from fastapi import APIRouter, Depends, HTTPException, status, Request
from pymongo.errors import DuplicateKeyError

from app.config.mongodb import collections
from app.core.dependencies import get_current_user
from app.core.security import (
    create_access_token,
    hash_password,
    verify_password,
)
from app.requests.auth import LoginRequest, RegisterRequest
from app.responses.user import UserResponse
from app.config.settings import settings
from app.core.rate_limit import limiter

auth_router = APIRouter(tags=["Auth"], prefix="/api/v1/auth")

# Computed once. Used in login so the response time is the same
# whether or not the email exists.
DUMMY_HASH = hash_password("dummy-password")


@auth_router.post("/register", status_code=status.HTTP_201_CREATED, description="Register a new user")
@limiter.limit(settings.REGISTER_RATE_LIMIT)
def register(request: Request, user_data: RegisterRequest):
    email = str(user_data.email).lower()

    # 1. Check whether email already exists
    if collections("users").find_one({"email": email}):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )

    # 2. Build the user document (hash the password, never store it raw)
    user = {
        "first_name": user_data.first_name,
        "last_name": user_data.last_name,
        "phone": user_data.phone,
        "email": email,
        "password": hash_password(user_data.password),
    }

    # 3. Save. The unique index is a backstop for simultaneous requests.
    try:
        collections("users").insert_one(user)
    except DuplicateKeyError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        ) from None

    return {"message": "User registered successfully"}


@auth_router.post("/login")
@limiter.limit(settings.LOGIN_RATE_LIMIT)
def login(request: Request, credentials: LoginRequest):
    email = str(credentials.email).lower()

    # 1. Find user by email
    user = collections("users").find_one({"email": email})

    # 2. Always verify a hash, even if the user doesn't exist
    hashed = user["password"] if user else DUMMY_HASH
    valid = verify_password(credentials.password, hashed)

    if not user or not valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    # 3. Generate and return the token
    token = create_access_token(data={"sub": str(user["_id"])})

    return {"token": token, "token_type": "bearer"}


@auth_router.get("/me", response_model=UserResponse)
def me(current_user: dict = Depends(get_current_user)):
    return UserResponse(
        id=str(current_user["_id"]),
        first_name=current_user["first_name"],
        last_name=current_user.get("last_name"),
        phone=current_user["phone"],
        email=current_user["email"],
    )

