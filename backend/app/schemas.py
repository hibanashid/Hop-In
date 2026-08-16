"""
Pydantic models for requests/responses. These are the contract between
the frontend and backend, and also what we ask the LLM to fill in.
"""
from enum import Enum
from pydantic import BaseModel, Field


class PaceEnum(str, Enum):
    relaxed = "relaxed"
    balanced = "balanced"
    packed = "packed"


class BudgetEnum(str, Enum):
    budget = "budget"
    mid_range = "mid_range"
    luxury = "luxury"


class TripRequest(BaseModel):
    destination: str = Field(..., examples=["Lisbon, Portugal"])
    start_date: str = Field(..., description="ISO date, e.g. 2026-09-10")
    end_date: str = Field(..., description="ISO date, e.g. 2026-09-13")
    interests: list[str] = Field(
        default_factory=list, examples=[["food", "history", "street art"]]
    )
    pace: PaceEnum = PaceEnum.balanced
    budget: BudgetEnum = BudgetEnum.mid_range
    travelers: int = Field(default=1, ge=1, le=20)
    home_base: str | None = Field(
        default=None, description="Hotel / neighborhood to anchor routes to"
    )
    notes: str | None = Field(default=None, description="Free-text preferences")


class Place(BaseModel):
    place_id: str
    name: str
    category: str
    address: str | None = None
    lat: float
    lng: float
    rating: float | None = None
    price_level: int | None = None


class ItineraryStop(BaseModel):
    place: Place
    start_time: str  # "09:00"
    end_time: str  # "10:30"
    why: str  # LLM's one-line rationale, tailored to the user's interests
    travel_minutes_from_previous: int | None = None


class DayPlan(BaseModel):
    day_number: int
    date: str
    theme: str
    stops: list[ItineraryStop]
    total_walking_km: float | None = None


class StaySuggestion(BaseModel):
    place: Place
    why: str  # rationale tied to budget/interests/location
    area: str | None = None  # neighborhood name, if distinct from place name


class ItineraryResponse(BaseModel):
    destination: str
    summary: str
    stay_suggestions: list[StaySuggestion] = Field(default_factory=list)
    days: list[DayPlan]
    tips: list[str] = Field(default_factory=list)


class AgentEvent(BaseModel):
    """Progress event streamed to the client while the agent works."""
    stage: str  # e.g. "searching_places", "optimizing_route", "writing_itinerary", "done"
    message: str
    data: dict | None = None
