from fastapi import APIRouter, HTTPException
from app.schemas.models import AdviceRequest, QueryRequest
from app.services.location_service import LocationService
from app.services.aqi_service import AQIService
from app.services.nlp_service import NLPService

router = APIRouter(prefix="/advisory", tags=["advisory"])
location_service = LocationService()
aqi_service = AQIService()
nlp_service = NLPService()


@router.post("/current")
async def current_advisory(request: AdviceRequest):
    try:
        loc = await location_service.resolve(
            request.location.city,
            request.location.pincode,
            request.location.country_code,
        )
        payload = await aqi_service.current_and_forecast(loc["latitude"], loc["longitude"])
        return aqi_service.summarize(
            payload,
            location_name=", ".join(filter(None, [loc["name"], loc.get("admin1"), loc.get("country")])),
            coordinates={"latitude": loc["latitude"], "longitude": loc["longitude"]},
            profile=request.profile.model_dump(),
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/forecast")
async def forecast(request: AdviceRequest):
    try:
        loc = await location_service.resolve(
            request.location.city,
            request.location.pincode,
            request.location.country_code,
        )
        payload = await aqi_service.current_and_forecast(loc["latitude"], loc["longitude"])
        return aqi_service.forecast(payload)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/heatmap")
async def heatmap(request: AdviceRequest):
    try:
        loc = await location_service.resolve(
            request.location.city,
            request.location.pincode,
            request.location.country_code,
        )
        return await aqi_service.nearby_points(loc["latitude"], loc["longitude"])
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/query")
async def query(request: QueryRequest):
    try:
        loc = await location_service.resolve(
            request.location.city,
            request.location.pincode,
            request.location.country_code,
        )
        payload = await aqi_service.current_and_forecast(loc["latitude"], loc["longitude"])
        advisory = aqi_service.summarize(
            payload,
            location_name=", ".join(filter(None, [loc["name"], loc.get("admin1"), loc.get("country")])),
            coordinates={"latitude": loc["latitude"], "longitude": loc["longitude"]},
            profile=request.profile.model_dump(),
        )
        intent = nlp_service.detect_intent(request.query)
        response = nlp_service.generate(intent, advisory, request.profile.model_dump())
        return {
            "intent": intent,
            "answer": response["answer"],
            "follow_up": response["follow_up"],
            "advisory": advisory,
        }
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))