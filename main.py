from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.staticfiles import StaticFiles
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app.api.router import api_router
from app.config.mongodb import close_mongodb_connection
from app.core.dependencies import verify_api_key
from app.core.rate_limit import limiter
from app.routers.docs import docs_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    close_mongodb_connection()


app = FastAPI(
    title="Contact IS API",
    version="v1.0.0",
    description="All endpoints for Contact IS API",
    lifespan=lifespan,
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)


# Rate Limiting
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)


# Static Files
app.mount("/storage", StaticFiles(directory="storage"), name="storage")


# API Routes (require the x-api-key header)
app.include_router(api_router, dependencies=[Depends(verify_api_key)])

# Documentation Routes (protected by the docs login page)
app.include_router(docs_router, prefix="/docs", include_in_schema=False)