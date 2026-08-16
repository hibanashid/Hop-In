from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.routers import itinerary

settings = get_settings()

app = FastAPI(
    title="HopIn API",
    description="AI-powered travel itinerary planning.",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(itinerary.router)


@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "llm_configured": settings.has_llm,
        "places_configured": settings.has_places,
        "routing_configured": settings.has_routing,
    }
