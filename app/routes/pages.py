import os

from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from app.routes.auth import get_current_user

router = APIRouter()

templates = Jinja2Templates(
    directory=os.path.join(os.path.dirname(os.path.dirname(__file__)), "templates")
)


def _render(template: str, request: Request, extra: dict | None = None):
    user = get_current_user(request)
    context = {"request": request, "user": user}
    if extra:
        context.update(extra)
    return templates.TemplateResponse(template, context)


# ------------------------------------------------------------------ #
# Public pages                                                         #
# ------------------------------------------------------------------ #

@router.get("/")
async def index(request: Request):
    return _render("index.html", request)


@router.get("/about")
async def about(request: Request):
    return _render("about.html", request)


@router.get("/how-it-works")
async def how_it_works(request: Request):
    return _render("how-it-works.html", request)


@router.get("/contact")
async def contact(request: Request):
    return _render("contact.html", request)


# ------------------------------------------------------------------ #
# Auth pages (redirect if already logged in)                           #
# ------------------------------------------------------------------ #

@router.get("/login")
async def login_page(request: Request):
    if get_current_user(request):
        return RedirectResponse(url="/dashboard", status_code=302)
    return _render("login.html", request)


@router.get("/signup")
async def signup_page(request: Request):
    if get_current_user(request):
        return RedirectResponse(url="/dashboard", status_code=302)
    return _render("signup.html", request)


# ------------------------------------------------------------------ #
# Protected pages                                                      #
# ------------------------------------------------------------------ #

@router.get("/dashboard")
async def dashboard(request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    return _render("dashboard.html", request)


@router.get("/workspace")
async def workspace(request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    return _render("workspace.html", request)


@router.get("/history")
async def history(request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    return _render("history.html", request)


@router.get("/settings")
async def settings_page(request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    return _render("settings.html", request)
