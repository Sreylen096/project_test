from fastapi import FastAPI
from contextlib import asynccontextmanager
from fastapi.staticfiles import StaticFiles
from app.config.mongodb import close_mongodb_connection
from app.api.router import api_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    close_mongodb_connection()

app = FastAPI(
    title='Contact IS API',
    version='v1.0.0',
    description='All endpoints for Contact IS API',

    # For Production, we must put as None on these 3 
    # docs_url=None,
    # redoc_url=None,
    # openapi_url=None
    )
app.mount("/storage", StaticFiles(directory="storage"), name="storage")
app.include_router(api_router)

