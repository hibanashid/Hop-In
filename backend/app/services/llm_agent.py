"""
Agentic itinerary generation.

Instead of "fetch places -> stuff into one big prompt -> hope the model
formats it right", the LLM drives the process itself: it calls tools to
search real places and check real travel times, decides what to include,
and finally calls a `build_itinerary` tool whose arguments *are* the
structured response we return to the frontend. This gets us:

  - grounded data (no hallucinated restaurant names/addresses)
  - a guaranteed-schema final answer (no brittle text parsing)
  - a natural place to stream progress events to the UI
"""
import json
from collections.abc import AsyncGenerator

import anthropic

from app.config import get_settings
from app.schemas import AgentEvent, ItineraryResponse, Place, StaySuggestion, TripRequest
from app.services import places as places_service
from app.services import routing as routing_service

TOOLS = [
    {
        "name": "search_places",
        "description": (
            "Search for real attractions, restaurants, or activities near the "
            "destination using natural language, e.g. 'rooftop bars with a view "
            "in Alfama'. Returns real places with ids, coordinates, and ratings."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "region_bias": {"type": "string", "description": "City/neighborhood to bias results toward"},
            },
            "required": ["query"],
        },
    },
    {
        "name": "estimate_travel_time",
        "description": (
            "Estimate walking travel time in minutes between two previously "
            "returned place_ids. Use this before ordering a day's stops so the "
            "route is actually walkable, not just plausible-looking."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "from_place_id": {"type": "string"},
                "to_place_id": {"type": "string"},
            },
            "required": ["from_place_id", "to_place_id"],
        },
    },
    {
        "name": "build_itinerary",
        "description": (
            "Return the FINAL structured itinerary. Call this exactly once, "
            "after you've searched places and checked travel times for each "
            "day. Only use place_id values that came from search_places."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "destination": {"type": "string"},
                "summary": {"type": "string", "description": "2-3 sentence overview tailored to the traveler"},
                "stay_suggestions": {
                    "type": "array",
                    "description": (
                        "2-3 real accommodation options (hotels/guesthouses/apartments) "
                        "matching the traveler's budget, found via search_places."
                    ),
                    "items": {
                        "type": "object",
                        "properties": {
                            "place_id": {"type": "string"},
                            "area": {"type": "string", "description": "Neighborhood name"},
                            "why": {"type": "string", "description": "Why this fits their budget/plans/location"},
                        },
                        "required": ["place_id", "why"],
                    },
                },
                "days": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "day_number": {"type": "integer"},
                            "date": {"type": "string"},
                            "theme": {"type": "string"},
                            "total_walking_km": {"type": "number"},
                            "stops": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "place_id": {"type": "string"},
                                        "start_time": {"type": "string"},
                                        "end_time": {"type": "string"},
                                        "why": {"type": "string"},
                                        "travel_minutes_from_previous": {"type": "integer"},
                                    },
                                    "required": ["place_id", "start_time", "end_time", "why"],
                                },
                            },
                        },
                        "required": ["day_number", "date", "theme", "stops"],
                    },
                },
                "tips": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["destination", "summary", "days"],
        },
    },
]

SYSTEM_PROMPT = """You are HopIn's trip-planning agent. You build practical, \
walkable day-by-day itineraries grounded in real places.

Rules:
- Always use search_places to find real candidates before including anything \
  in the itinerary. Never invent a place name, address, or rating.
- Use estimate_travel_time to sanity-check that a day's stops are geographically \
  sensible for the traveler's pace before finalizing.
- Respect the traveler's pace: "relaxed" = 2-3 sightseeing stops/day, "balanced" \
  = 4-5, "packed" = 6-8. Meal stops (below) are always in addition to this count, \
  not part of it.
- EVERY day must include a lunch stop (roughly 12:00-14:00) and a dinner stop \
  (roughly 19:00-21:00), each found via a dedicated search_places call for \
  restaurants/cafes near that point in the day's route -- not left to chance or \
  to the traveler happening to list "food" as an interest. Skip breakfast unless \
  the traveler asks for it (most travelers eat at their hotel).
- Place meal stops near whatever the traveler is doing right before/after them \
  geographically, so the day stays walkable -- don't send someone across town \
  just for lunch.
- Respect budget level when choosing restaurants/activities (price_level field).
- Write each stop's "why" as one specific sentence tied to the traveler's stated \
  interests -- not generic praise. For meal stops, mention the cuisine or a \
  specific dish/specialty if the place data suggests one.
- Call build_itinerary exactly once, as your final action, using only place_id \
  values returned by search_places.
- Also search_places for accommodation (e.g. "boutique hotels in <neighborhood>", \
  "budget guesthouses near <area>") and include 2-3 stay_suggestions matching the \
  traveler's budget level. If a home_base was given, treat it as already decided -- \
  skip stay_suggestions entirely. Otherwise favor a neighborhood central to the \
  places you've planned, so the traveler isn't commuting far each day.
"""


async def run_agent(trip: TripRequest) -> AsyncGenerator[AgentEvent, None]:
    """
    Runs the tool-calling loop, yielding progress events. The final yielded
    event has stage="done" and data={"itinerary": <ItineraryResponse dict>}.
    """
    settings = get_settings()
    if not settings.has_llm:
        yield AgentEvent(stage="error", message="ANTHROPIC_API_KEY is not configured.")
        return

    client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
    place_registry: dict[str, Place] = {}

    user_prompt = (
        f"Plan a trip to {trip.destination} from {trip.start_date} to {trip.end_date} "
        f"for {trip.travelers} traveler(s).\n"
        f"Interests: {', '.join(trip.interests) or 'open to suggestions'}\n"
        f"Pace: {trip.pace.value}. Budget: {trip.budget.value}.\n"
        + (f"Home base / anchor point: {trip.home_base}\n" if trip.home_base else "")
        + (f"Additional notes: {trip.notes}\n" if trip.notes else "")
    )

    messages = [{"role": "user", "content": user_prompt}]
    yield AgentEvent(stage="starting", message=f"Planning your trip to {trip.destination}...")

    for _ in range(12):  # hard cap so a stuck agent can't loop forever
        response = await client.messages.create(
            model=settings.anthropic_model,
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )

        tool_uses = [b for b in response.content if b.type == "tool_use"]
        if not tool_uses:
            yield AgentEvent(stage="error", message="Agent finished without producing an itinerary.")
            return

        messages.append({"role": "assistant", "content": response.content})
        tool_results = []

        for block in tool_uses:
            if block.name == "search_places":
                query = block.input["query"]
                region = block.input.get("region_bias") or trip.destination
                yield AgentEvent(stage="searching_places", message=f"Searching: {query}")
                found = await places_service.search_places(query, region_bias=region)
                for p in found:
                    place_registry[p.place_id] = p
                result_payload = [p.model_dump() for p in found]

            elif block.name == "estimate_travel_time":
                a = place_registry.get(block.input["from_place_id"])
                b = place_registry.get(block.input["to_place_id"])
                if not a or not b:
                    result_payload = {"error": "Unknown place_id -- use ids from search_places only."}
                else:
                    yield AgentEvent(stage="checking_routes", message=f"Checking route: {a.name} -> {b.name}")
                    matrix = await routing_service.travel_time_matrix([a, b])
                    result_payload = {"minutes": matrix[0][1]}

            elif block.name == "build_itinerary":
                yield AgentEvent(stage="writing_itinerary", message="Finalizing your itinerary...")
                itinerary = _assemble_itinerary(block.input, place_registry)
                yield AgentEvent(stage="done", message="Itinerary ready.", data={"itinerary": itinerary.model_dump()})
                return

            else:
                result_payload = {"error": f"Unknown tool {block.name}"}

            tool_results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": json.dumps(result_payload),
            })

        messages.append({"role": "user", "content": tool_results})

    yield AgentEvent(stage="error", message="Agent exceeded max steps without finishing.")


MEAL_KEYWORDS = ("restaurant", "cafe", "café", "bistro", "eatery", "diner", "food", "bar", "bakery")


def _has_meal_in_window(stops: list[dict], window_start: str, window_end: str) -> bool:
    """Heuristic: does this day have a food-ish stop whose start_time overlaps the window?"""
    for s in stops:
        category = (s["place"].get("category") or "").lower()
        name = (s["place"].get("name") or "").lower()
        is_food = any(k in category or k in name for k in MEAL_KEYWORDS)
        if is_food and window_start <= s["start_time"] <= window_end:
            return True
    return False


def _assemble_itinerary(raw: dict, registry: dict[str, Place]) -> ItineraryResponse:
    """Resolve place_id references from the model's tool call into full Place objects."""
    days = []
    tips = list(raw.get("tips", []))

    for d in raw.get("days", []):
        stops = []
        for s in d.get("stops", []):
            place = registry.get(s["place_id"])
            if not place:
                continue  # skip anything not grounded in a real search result
            stops.append({
                "place": place.model_dump(),
                "start_time": s["start_time"],
                "end_time": s["end_time"],
                "why": s["why"],
                "travel_minutes_from_previous": s.get("travel_minutes_from_previous"),
            })

        # Safety net: prompt instructions alone don't guarantee the model complied,
        # so flag (rather than silently trust) a day that's missing a real meal stop.
        day_num = d["day_number"]
        if not _has_meal_in_window(stops, "11:30", "15:00"):
            tips.append(f"Heads up: Day {day_num} doesn't have a lunch stop scheduled -- you may want to add one.")
        if not _has_meal_in_window(stops, "18:00", "22:00"):
            tips.append(f"Heads up: Day {day_num} doesn't have a dinner stop scheduled -- you may want to add one.")

        days.append({
            "day_number": day_num,
            "date": d["date"],
            "theme": d["theme"],
            "stops": stops,
            "total_walking_km": d.get("total_walking_km"),
        })

    stay_suggestions = []
    for s in raw.get("stay_suggestions", []):
        place = registry.get(s["place_id"])
        if not place:
            continue  # skip anything not grounded in a real search result
        stay_suggestions.append({"place": place.model_dump(), "why": s["why"], "area": s.get("area")})

    return ItineraryResponse(
        destination=raw["destination"],
        summary=raw["summary"],
        stay_suggestions=stay_suggestions,
        days=days,
        tips=tips,
    )
