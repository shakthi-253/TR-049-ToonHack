from __future__ import annotations
import httpx
from app.core.config import settings


class LocationService:
    async def resolve(self, city: str | None, pincode: str | None, country_code: str = "IN") -> dict:
        query = pincode or city
        if not query:
            raise ValueError("Provide either city or pincode")

        params = {
            "name": query,
            "count": 1,
            "language": "en",
            "format": "json",
        }

        if country_code:
            params["countryCode"] = country_code

        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.get(settings.open_meteo_geocode_url, params=params)
            response.raise_for_status()
            payload = response.json()

        results = payload.get("results") or []
        if not results:
            raise ValueError("Location not found")

        top = results[0]
        return {
            "name": top.get("name"),
            "admin1": top.get("admin1"),
            "country": top.get("country"),
            "latitude": top.get("latitude"),
            "longitude": top.get("longitude"),
        }