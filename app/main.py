import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.errors import install_error_handlers
from app.routers import auth, books, search
from app.storage import BookStore
from app.users import UserStore


def allowed_origins() -> list[str]:
    raw = os.environ.get("CORS_ORIGINS", "http://localhost:5173")
    return [origin.strip() for origin in raw.split(",") if origin.strip()]


def create_app() -> FastAPI:
    app = FastAPI(title="api-drills", version="1.0.0")
    app.state.books = BookStore()
    app.state.users = UserStore()
    app.state.catalog = search.create_catalog()
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins(),
        allow_methods=["GET", "POST", "PATCH", "DELETE"],
        allow_headers=["Authorization", "Content-Type"],
    )
    install_error_handlers(app)
    app.include_router(books.router)
    app.include_router(auth.router)
    app.include_router(search.router)
    return app
