from fastapi import FastAPI, Request
from fastapi.exceptions import HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.db.client import close_pool, open_pool
from app.routes.employees import router as employees_router
from app.routes.orgs import router as orgs_router
from app.routes.scheduling import router as scheduling_router

settings = get_settings()

app = FastAPI(title="Shift Scheduling API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    open_pool()


@app.on_event("shutdown")
def on_shutdown() -> None:
    close_pool()


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    _ = request
    detail = exc.detail
    if isinstance(detail, dict) and "error" in detail:
        return JSONResponse(status_code=exc.status_code, content=detail)
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": "HTTP_ERROR",
                "message": str(detail),
                "details": {},
            }
        },
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    _ = request
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "Unexpected server error.",
                "details": {},
            }
        },
    )


@app.get("/health")
def healthcheck():
    return {"status": "ok"}


app.include_router(orgs_router, prefix="/api")
app.include_router(employees_router, prefix="/api")
app.include_router(scheduling_router, prefix="/api")

