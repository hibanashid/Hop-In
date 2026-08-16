import json

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from app.schemas import ItineraryResponse, TripRequest
from app.services.llm_agent import run_agent

router = APIRouter(prefix="/api/itinerary", tags=["itinerary"])


@router.post("", response_model=ItineraryResponse)
async def create_itinerary(trip: TripRequest) -> ItineraryResponse:
    """Generate an itinerary and return it once fully built (no progress updates)."""
    itinerary = None
    async for event in run_agent(trip):
        if event.stage == "done":
            itinerary = ItineraryResponse(**event.data["itinerary"])
        elif event.stage == "error":
            raise ValueError(event.message)
    if itinerary is None:
        raise ValueError("Agent did not return an itinerary.")
    return itinerary


@router.post("/stream")
async def create_itinerary_stream(trip: TripRequest) -> StreamingResponse:
    """
    Same as above, but streams Server-Sent Events for each agent step
    (searching places, checking routes, writing itinerary, done/error).
    The frontend uses this to show live progress instead of a blank spinner.
    """
    async def event_source():
        async for event in run_agent(trip):
            yield f"data: {json.dumps(event.model_dump())}\n\n"

    return StreamingResponse(event_source(), media_type="text/event-stream")
