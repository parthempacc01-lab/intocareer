from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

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
    profile_router,
    reminders_router,
    resumes_router,
)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    description="IntoCareer — Intelligent Job & Internship Management Platform",
    version="1.0.0",
)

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


@app.get("/health")
def health_check():
    return {"status": "ok", "app": settings.APP_NAME}
