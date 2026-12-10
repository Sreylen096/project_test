from fastapi import FastAPI
from app.routers.contact import contact_router
from dotenv import load_dotenv
from fastapi.staticfiles import StaticFiles

load_dotenv('.env')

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
app.include_router(contact_router)

