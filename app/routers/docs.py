
import secrets

from fastapi import APIRouter, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.openapi.utils import get_openapi

from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired

from app.config.settings import settings


docs_router = APIRouter()

templates = Jinja2Templates(directory="app/templates")

serializer = URLSafeTimedSerializer(settings.DOCS_SESSION_SECRET)

SESSION_COOKIE = "docs_session"
SESSION_MAX_AGE = 3600


def is_docs_authenticated(request: Request) -> bool:
    token = request.cookies.get(SESSION_COOKIE)

    if not token:
        return False

    try:
        data = serializer.loads(token, max_age=SESSION_MAX_AGE)
        return data.get("authenticated") is True
    except (BadSignature, SignatureExpired):
        return False


@docs_router.get("/", response_class=HTMLResponse)
@docs_router.get("/login", response_class=HTMLResponse)
async def docs_login_page(request: Request):

    if is_docs_authenticated(request):
        return RedirectResponse("/docs/swagger", status_code=303)

    return templates.TemplateResponse(
        request=request,
        name="docs_login.html",
        context={"error": request.query_params.get("error") == "1"}
    )


@docs_router.post("/login")
async def docs_login(api_key: str = Form(...)):

    if not secrets.compare_digest(api_key, settings.API_KEY_DOC):
        return RedirectResponse(
            "/docs/login?error=1",
            status_code=303
        )

    token = serializer.dumps({"authenticated": True})

    response = RedirectResponse("/docs/swagger", status_code=303)

    response.set_cookie(
        key=SESSION_COOKIE,
        value=token,
        httponly=True,
        secure=False,  # True in HTTPS production
        samesite="strict",
        max_age=SESSION_MAX_AGE,
        path="/docs"
    )

    return response


@docs_router.get("/swagger")
async def swagger_docs(request: Request):

    if not is_docs_authenticated(request):
        return RedirectResponse("/docs/login", status_code=303)

    return get_swagger_ui_html(
        openapi_url="/docs/openapi.json",
        title="Contact IS API - Swagger UI"
    )


@docs_router.get("/openapi.json")
async def openapi(request: Request):

    if not is_docs_authenticated(request):
        raise HTTPException(status_code=401, detail="Unauthorized")

    return get_openapi(
        title=request.app.title,
        version=request.app.version,
        routes=request.app.routes
    )


@docs_router.post("/logout")
async def docs_logout():

    response = RedirectResponse("/docs/login", status_code=303)

    response.delete_cookie(
        key=SESSION_COOKIE,
        path="/docs"
    )

    return response
