"""
Google Places API (New) client.

Uses the `places:searchText` endpoint, which is the current-generation
replacement for the legacy Text Search / Nearby Search APIs. Falls back to
small deterministic mock data when no API key is configured, so the rest
of the app is runnable/demo-able without live credentials.
"""
import hashlib
import httpx

from app.config import get_settings
from app.schemas import Place
from app.services.cache import cache_get, cache_set

PLACES_URL = "https://places.googleapis.com/v1/places:searchText"

FIELD_MASK = ",".join([
    "places.id",
    "places.displayName",
    "places.formattedAddress",
    "places.location",
    "places.rating",
    "places.priceLevel",
    "places.primaryTypeDisplayName",
])


def _cache_key(query: str, region: str | None) -> str:
    raw = f"places:{query}:{region or ''}"
    return hashlib.sha256(raw.encode()).hexdigest()


async def search_places(query: str, region_bias: str | None = None, max_results: int = 8) -> list[Place]:
    """
    Search for places matching a natural-language query, e.g.
    "cozy brunch spots in Alfama, Lisbon" or "modern art museums near Baixa".
    """
    settings = get_settings()
    key = _cache_key(query, region_bias)
    cached = await cache_get(key)
    if cached:
        return [Place(**p) for p in cached]

    if not settings.has_places:
        results = _mock_places(query)
        await cache_set(key, [p.model_dump() for p in results])
        return results

    full_query = f"{query} in {region_bias}" if region_bias else query
    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.post(
            PLACES_URL,
            headers={
                "Content-Type": "application/json",
                "X-Goog-Api-Key": settings.google_places_api_key,
                "X-Goog-FieldMask": FIELD_MASK,
            },
            json={"textQuery": full_query, "maxResultCount": max_results},
        )
        resp.raise_for_status()
        data = resp.json()

    results = []
    for p in data.get("places", []):
        loc = p.get("location", {})
        results.append(
            Place(
                place_id=p.get("id", ""),
                name=p.get("displayName", {}).get("text", "Unknown"),
                category=p.get("primaryTypeDisplayName", {}).get("text", "Place"),
                address=p.get("formattedAddress"),
                lat=loc.get("latitude", 0.0),
                lng=loc.get("longitude", 0.0),
                rating=p.get("rating"),
                price_level=_price_level_to_int(p.get("priceLevel")),
            )
        )

    await cache_set(key, [r.model_dump() for r in results])
    return results


def _price_level_to_int(level: str | None) -> int | None:
    mapping = {
        "PRICE_LEVEL_FREE": 0,
        "PRICE_LEVEL_INEXPENSIVE": 1,
        "PRICE_LEVEL_MODERATE": 2,
        "PRICE_LEVEL_EXPENSIVE": 3,
        "PRICE_LEVEL_VERY_EXPENSIVE": 4,
    }
    return mapping.get(level) if level else None


def _mock_places(query: str) -> list[Place]:
    """Deterministic placeholder data so the app runs without an API key."""
    base_lat, base_lng = 38.7223, -9.1393  # Lisbon, as a reasonable default
    return [
        Place(
            place_id=f"mock-{i}",
            name=f"{query.title()} Spot #{i + 1}",
            category=query.split()[0].title() if query else "Place",
            address="123 Example Street",
            lat=base_lat + i * 0.003,
            lng=base_lng + i * 0.003,
            rating=4.2 + (i % 3) * 0.2,
            price_level=(i % 4),
        )
        for i in range(6)
    ]
