"""
OpenRouteService client. Two jobs:

1. `travel_time_matrix` - pairwise walking/driving time between a set of
   places, used to figure out which stops are actually close together.
2. `order_stops` - a practical (not optimal-TSP) nearest-neighbor ordering
   using that matrix, so a day's itinerary doesn't zig-zag across town.

Falls back to straight-line (haversine) estimates when no ORS key is set.
"""
import math
import httpx

from app.config import get_settings
from app.schemas import Place

MATRIX_URL = "https://api.openrouteservice.org/v2/matrix/{profile}"

PACE_TO_PROFILE = {
    "walking": "foot-walking",
    "driving": "driving-car",
}


async def travel_time_matrix(places: list[Place], profile: str = "walking") -> list[list[float]]:
    """Returns a minutes matrix: matrix[i][j] = travel time from places[i] to places[j]."""
    settings = get_settings()

    if not settings.has_routing or len(places) < 2:
        return _haversine_matrix(places)

    ors_profile = PACE_TO_PROFILE.get(profile, "foot-walking")
    locations = [[p.lng, p.lat] for p in places]

    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.post(
            MATRIX_URL.format(profile=ors_profile),
            headers={
                "Authorization": settings.ors_api_key,
                "Content-Type": "application/json",
            },
            json={"locations": locations, "metrics": ["duration"], "units": "m"},
        )
        if resp.status_code != 200:
            # Degrade gracefully rather than failing the whole itinerary
            return _haversine_matrix(places)
        data = resp.json()

    durations = data.get("durations")
    if not durations:
        return _haversine_matrix(places)

    return [[round(d / 60, 1) if d is not None else 0.0 for d in row] for row in durations]


def order_stops(places: list[Place], matrix: list[list[float]], start_index: int = 0) -> list[int]:
    """
    Nearest-neighbor ordering starting from `start_index` (e.g. the hotel
    or first stop). This is a practical heuristic, not a true TSP solver --
    good enough for a half-dozen stops in a day and much cheaper to run.
    """
    n = len(places)
    if n == 0:
        return []
    visited = {start_index}
    order = [start_index]
    current = start_index
    while len(visited) < n:
        candidates = [(matrix[current][j], j) for j in range(n) if j not in visited]
        _, nxt = min(candidates)
        order.append(nxt)
        visited.add(nxt)
        current = nxt
    return order


def _haversine_matrix(places: list[Place]) -> list[list[float]]:
    """Straight-line distance converted to a rough walking-time estimate (5 km/h)."""
    def minutes(a: Place, b: Place) -> float:
        R = 6371  # km
        lat1, lon1, lat2, lon2 = map(math.radians, [a.lat, a.lng, b.lat, b.lng])
        dlat, dlon = lat2 - lat1, lon2 - lon1
        h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
        km = 2 * R * math.asin(math.sqrt(h))
        return round((km / 5) * 60, 1)  # 5 km/h walking pace

    return [[0.0 if i == j else minutes(a, b) for j, b in enumerate(places)] for i, a in enumerate(places)]
