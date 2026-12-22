"""Khởi động bằng python -m uvicorn app.main:app."""

import sqlite3
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from . import catalog, live
from .db import DEFAULT, ROOT, initialize


def create_app(path=DEFAULT, *, admin_password=None, seed=True):
    @asynccontextmanager
    async def lifespan(app):
        initialize(path, admin_password=admin_password, seed=seed)
        yield

    app = FastAPI(
        title="CubeRank Live",
        version="1.0",
        lifespan=lifespan,
        description="IE221 · Điểm thời gian dùng 1/100 giây. DNF = -1, DNS = -2. Đăng nhập và dán access_token vào Authorize.",
    )
    app.state.path = path
    app.include_router(catalog.router)
    app.include_router(live.router)

    @app.exception_handler(sqlite3.IntegrityError)
    async def conflict(request: Request, exc):
        return JSONResponse(
            status_code=409, content={"detail": "Dữ liệu bị trùng hoặc vi phạm liên kết."}
        )

    @app.get("/", include_in_schema=False)
    def index():
        return FileResponse(ROOT / "web" / "index.html", headers={"Cache-Control": "no-cache"})

    app.mount("/static", StaticFiles(directory=ROOT / "web"), name="static")
    return app


app = create_app()
