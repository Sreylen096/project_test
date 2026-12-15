from fastapi import APIRouter
from app.routers.contact import contact_router
from app.routers.auth import auth_router

api_router = APIRouter()

api_router.include_router(contact_router)
api_router.include_router(auth_router)
