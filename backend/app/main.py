import logging
import time
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.database import Base, engine
from app.routers import (
    analytics_router,
    auth_router,
    coach_router,
    discovery_router,
    goals_router,
    intelligence_router,
    interview_router,
    jobs_router,
    match_router,
    notifications_router,
    phase3_router,
    profile_router,
    readiness_router,
    reminders_router,
    resumes_router,
)

settings.validate_production_secrets()
Base.metadata.create_all(bind=engine)

logger = logging.getLogger("applyos")

app = FastAPI(
    title=settings.APP_NAME,
    description="IntoCareer — Intelligent Job & Internship Management Platform",
    version="1.0.0",
)


@app.middleware("http")
async def error_tracking_middleware(request: Request, call_next):
    start = time.monotonic()
    try:
        response = await call_next(request)
        return response
    except Exception as exc:
        duration_ms = round((time.monotonic() - start) * 1000, 1)
        logger.exception("Unhandled error on %s %s (%sms): %s", request.method, request.url.path, duration_ms, exc)
        return JSONResponse(status_code=500, content={"detail": "Internal server error"})

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(jobs_router.router)
app.include_router(resumes_router.router)
app.include_router(match_router.router)
app.include_router(interview_router.router)
app.include_router(analytics_router.router)
app.include_router(reminders_router.router)
app.include_router(notifications_router.router)
app.include_router(profile_router.router)
app.include_router(goals_router.router)
app.include_router(discovery_router.router)
app.include_router(intelligence_router.router)
app.include_router(coach_router.router)
app.include_router(readiness_router.router)
app.include_router(phase3_router.router)


@app.get("/health")
def health_check():
    return {"status": "ok", "app": settings.APP_NAME}
