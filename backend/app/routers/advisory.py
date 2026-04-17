from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, Literal, Dict
import os
import json
import math
import requests

try:
    from openai import OpenAI
except Exception:
    OpenAI = None

router = APIRouter(prefix="/advisory", tags=["advisory"])


class LocationInput(BaseModel):
    city: Optional[str] = None
    pincode: Optional[str] = None
    country_code: Optional[str] = "IN"


class ProfileInput(BaseModel):
    age_group: Literal["child", "adult", "elderly"]
    health_condition: Literal["asthma", "heart_disease", "none"]


class AQIRequest(BaseModel):
    location: LocationInput
    profile: ProfileInput


class QueryRequest(BaseModel):
    location: LocationInput
    profile: ProfileInput
    query: str


class TranslateRequest(BaseModel):
    aqi_score: float
    category: str
    age_group: Literal["child", "adult", "elderly"]
    health_condition: Literal["asthma", "heart_disease", "none"]
    pollutants: Dict[str, Optional[float]]


def geocode_location(location: LocationInput):
    query = location.city or location.pincode
    if not query:
        raise HTTPException(status_code=400, detail="City or pincode is required.")

    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {
        "name": query,
        "count": 1,
        "language": "en",
        "format": "json",
    }

    res = requests.get(url, params=params, timeout=20)
    if res.status_code != 200:
        raise HTTPException(status_code=502, detail="Geocoding service failed.")

    data = res.json()
    results = data.get("results", [])
    if not results:
        raise HTTPException(status_code=404, detail="Location not found.")

    item = results[0]
    return {
        "name": item.get("name", query),
        "latitude": item["latitude"],
        "longitude": item["longitude"],
        "country": item.get("country", location.country_code or "Unknown"),
    }


def fetch_air_quality(lat: float, lon: float):
    url = "https://air-quality-api.open-meteo.com/v1/air-quality"
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "pm2_5,nitrogen_dioxide,ozone,european_aqi,us_aqi",
        "timezone": "auto",
        "forecast_days": 2,
    }

    res = requests.get(url, params=params, timeout=20)
    if res.status_code != 200:
        raise HTTPException(status_code=502, detail="Air quality API failed.")

    return res.json()


def safe_get_current(hourly_data: dict, key: str):
    arr = hourly_data.get(key, [])
    if isinstance(arr, list) and len(arr) > 0:
        return arr[0]
    return None


def sub_index_pm25(v):
    if v is None:
        return 0
    if v <= 30:
        return (50 / 30) * v
    if v <= 60:
        return 50 + ((50 / 30) * (v - 30))
    if v <= 90:
        return 100 + ((100 / 30) * (v - 60))
    if v <= 120:
        return 200 + ((100 / 30) * (v - 90))
    if v <= 250:
        return 300 + ((100 / 130) * (v - 120))
    return 400 + ((100 / 130) * (v - 250))


def sub_index_no2(v):
    if v is None:
        return 0
    if v <= 40:
        return (50 / 40) * v
    if v <= 80:
        return 50 + ((50 / 40) * (v - 40))
    if v <= 180:
        return 100 + ((100 / 100) * (v - 80))
    if v <= 280:
        return 200 + ((100 / 100) * (v - 180))
    if v <= 400:
        return 300 + ((100 / 120) * (v - 280))
    return 400 + ((100 / 120) * (v - 400))


def sub_index_o3(v):
    if v is None:
        return 0
    if v <= 50:
        return (50 / 50) * v
    if v <= 100:
        return 50 + ((50 / 50) * (v - 50))
    if v <= 168:
        return 100 + ((100 / 68) * (v - 100))
    if v <= 208:
        return 200 + ((100 / 40) * (v - 168))
    if v <= 748:
        return 300 + ((100 / 540) * (v - 208))
    return 400 + ((100 / 252) * (v - 748))


def compute_aqi(pm25, no2, o3):
    subs = {
        "PM2.5": sub_index_pm25(pm25),
        "NO2": sub_index_no2(no2),
        "O3": sub_index_o3(o3),
    }
    dominant = max(subs, key=subs.get)
    score = round(subs[dominant])
    return score, dominant


def aqi_category(score: float):
    if score <= 50:
        return "Good"
    if score <= 100:
        return "Satisfactory"
    if score <= 200:
        return "Moderate"
    if score <= 300:
        return "Poor"
    if score <= 400:
        return "Very Poor"
    return "Severe"


def risk_level(score: float):
    if score <= 50:
        return "Safe"
    if score <= 100:
        return "Caution"
    if score <= 200:
        return "Harmful"
    return "Hazardous"


def build_recommendations(score, age_group, health_condition):
    recs = []

    if score <= 50:
        recs.append("Outdoor activity is generally safe.")
    elif score <= 100:
        recs.append("Sensitive people should reduce long outdoor exposure.")
    elif score <= 200:
        recs.append("Limit prolonged outdoor activity, especially near roads.")
    else:
        recs.append("Avoid outdoor exposure unless necessary.")

    if age_group == "child":
        recs.append("Children should avoid heavy outdoor play during peak pollution hours.")
    elif age_group == "elderly":
        recs.append("Older adults should minimize exertion outdoors and monitor breathing comfort.")

    if health_condition == "asthma":
        recs.append("Carry your inhaler and avoid strenuous outdoor activity.")
    elif health_condition == "heart_disease":
        recs.append("Avoid physical exertion outside and watch for chest discomfort or breathlessness.")
    else:
        recs.append("Stay hydrated and prefer cleaner indoor spaces when pollution rises.")

    return recs[:4]


def build_alerts(score, health_condition):
    alerts = []
    if score > 100:
        alerts.append("Air quality is elevated for sensitive groups.")
    if score > 200:
        alerts.append("Strong caution: outdoor exertion should be minimized.")
    if health_condition in ("asthma", "heart_disease") and score > 80:
        alerts.append("Health-sensitive users should be extra careful today.")
    return alerts


def build_rule_based_advice(aqi_score: float, category: str, age_group: str, health_condition: str, pollutants: dict):
    risk = risk_level(aqi_score)

    explanation = (
        f"The current air quality is {category.lower()} with an AQI around {aqi_score:.0f}. "
        f"This may affect you differently based on age and health condition."
    )

    actions = build_recommendations(aqi_score, age_group, health_condition)

    pm25 = pollutants.get("pm25")
    no2 = pollutants.get("no2")
    o3 = pollutants.get("o3")

    if pm25 is not None and pm25 > 35:
        actions.append("PM2.5 is elevated, so a well-fitted mask can help outdoors.")
    if no2 is not None and no2 > 100:
        actions.append("Avoid traffic-heavy roads because NO2 is elevated.")
    if o3 is not None and o3 > 100:
        actions.append("Avoid intense exercise during sunny afternoon hours because ozone is elevated.")

    return {
        "risk_level": risk,
        "explanation": explanation,
        "actions": actions[:5],
        "source": "rule-based"
    }


@router.post("/current")
async def current_advisory(payload: AQIRequest):
    location = geocode_location(payload.location)
    aq = fetch_air_quality(location["latitude"], location["longitude"])
    hourly = aq.get("hourly", {})

    pm25 = safe_get_current(hourly, "pm2_5")
    no2 = safe_get_current(hourly, "nitrogen_dioxide")
    o3 = safe_get_current(hourly, "ozone")

    score, dominant = compute_aqi(pm25, no2, o3)
    category = aqi_category(score)

    return {
        "location_name": location["name"],
        "aqi_score": score,
        "category": category,
        "risk_level": risk_level(score),
        "dominant_pollutant": dominant,
        "pollutants": {
            "pm25": pm25,
            "no2": no2,
            "o3": o3
        },
        "recommendations": build_recommendations(
            score,
            payload.profile.age_group,
            payload.profile.health_condition
        ),
        "alerts": build_alerts(score, payload.profile.health_condition),
        "coordinates": [location["latitude"], location["longitude"]]
    }


@router.post("/forecast")
async def forecast(payload: AQIRequest):
    location = geocode_location(payload.location)
    aq = fetch_air_quality(location["latitude"], location["longitude"])
    hourly = aq.get("hourly", {})

    times = hourly.get("time", [])[:24]
    pm25_list = hourly.get("pm2_5", [])[:24]
    no2_list = hourly.get("nitrogen_dioxide", [])[:24]
    o3_list = hourly.get("ozone", [])[:24]

    values = []
    for i in range(min(len(times), len(pm25_list), len(no2_list), len(o3_list))):
        score, _ = compute_aqi(pm25_list[i], no2_list[i], o3_list[i])
        values.append(score)

    hours = [t[-5:] if isinstance(t, str) else str(i) for i, t in enumerate(times[:len(values)])]

    if not values:
        raise HTTPException(status_code=502, detail="No forecast data returned by air quality API.")

    best_idx = values.index(min(values))
    moving_avg = []
    for i in range(len(values)):
        window = values[max(0, i - 1): min(len(values), i + 2)]
        moving_avg.append(sum(window) / len(window))

    rmse = math.sqrt(sum((values[i] - moving_avg[i]) ** 2 for i in range(len(values))) / len(values))

    return {
        "hours": hours,
        "aqi_values": [round(v) for v in values],
        "best_time": hours[best_idx],
        "method": "3-point moving average over pollutant-derived AQI values",
        "rmse_note": f"Baseline smoothing RMSE: {rmse:.2f} AQI points."
    }


@router.post("/heatmap")
async def heatmap(payload: AQIRequest):
    location = geocode_location(payload.location)
    lat = location["latitude"]
    lon = location["longitude"]

    offsets = [
        (0.0, 0.0),
        (0.02, 0.02),
        (-0.02, 0.01),
        (0.01, -0.02),
        (-0.015, -0.015),
    ]

    points = []
    for i, (dlat, dlon) in enumerate(offsets):
        p_lat = lat + dlat
        p_lon = lon + dlon
        aq = fetch_air_quality(p_lat, p_lon)
        hourly = aq.get("hourly", {})

        pm25 = safe_get_current(hourly, "pm2_5")
        no2 = safe_get_current(hourly, "nitrogen_dioxide")
        o3 = safe_get_current(hourly, "ozone")
        score, _ = compute_aqi(pm25, no2, o3)

        points.append({
            "name": f"Nearby Point {i + 1}",
            "lat": p_lat,
            "lng": p_lon,
            "aqi": score,
            "risk_level": risk_level(score)
        })

    return points


@router.post("/query")
async def query_advisor(payload: QueryRequest):
    location = geocode_location(payload.location)
    aq = fetch_air_quality(location["latitude"], location["longitude"])
    hourly = aq.get("hourly", {})

    pm25 = safe_get_current(hourly, "pm2_5")
    no2 = safe_get_current(hourly, "nitrogen_dioxide")
    o3 = safe_get_current(hourly, "ozone")

    score, dominant = compute_aqi(pm25, no2, o3)
    category = aqi_category(score)

    q = payload.query.lower()

    if "exercise" in q or "run" in q or "workout" in q:
        answer = (
            "Outdoor exercise is okay only if symptoms are absent and pollution is not too high."
            if score <= 100 else
            "It is better to avoid strenuous outdoor exercise right now."
        )
    elif "safe to go outside" in q or "go outside" in q:
        answer = (
            "It is generally safe for short outdoor trips."
            if score <= 100 else
            "Short outdoor trips are possible, but sensitive users should be cautious."
        )
    elif "mask" in q:
        answer = (
            "A mask is optional for most people right now."
            if score <= 80 else
            "A well-fitted mask is a good idea, especially for sensitive groups."
        )
    else:
        answer = "Air quality guidance depends on current pollution and your health profile. Check the personalized recommendations below."

    return {
        "intent": "health_query",
        "answer": answer,
        "follow_up": f"Dominant pollutant right now is {dominant}. Want advice for commute, school, mask use, or exercise?",
        "advisory": {
            "location_name": location["name"],
            "aqi_score": score,
            "category": category,
            "risk_level": risk_level(score),
            "dominant_pollutant": dominant,
            "pollutants": {
                "pm25": pm25,
                "no2": no2,
                "o3": o3
            },
            "recommendations": build_recommendations(
                score,
                payload.profile.age_group,
                payload.profile.health_condition
            ),
            "alerts": build_alerts(score, payload.profile.health_condition),
            "coordinates": [location["latitude"], location["longitude"]]
        }
    }


@router.post("/translate")
async def translate_advisory(payload: TranslateRequest):
    api_key = os.getenv("OPENAI_API_KEY")

    fallback = build_rule_based_advice(
        payload.aqi_score,
        payload.category,
        payload.age_group,
        payload.health_condition,
        payload.pollutants
    )

    if not api_key or OpenAI is None:
        return fallback

    try:
        client = OpenAI(api_key=api_key)

        prompt = f"""
Return JSON only with keys: risk_level, explanation, actions, source.

AQI Score: {payload.aqi_score}
Category: {payload.category}
Age Group: {payload.age_group}
Health Condition: {payload.health_condition}
PM2.5: {payload.pollutants.get('pm25')}
NO2: {payload.pollutants.get('no2')}
O3: {payload.pollutants.get('o3')}

Rules:
- explanation should be plain-language and short
- actions must be 3 to 5 personalized items
- source must be "openai"
- risk_level must be one of Safe, Caution, Harmful, Hazardous
"""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            temperature=0.2,
            messages=[
                {"role": "system", "content": "You are an AQI health advisor that returns valid JSON only."},
                {"role": "user", "content": prompt}
            ]
        )

        text = response.choices[0].message.content.strip()
        data = json.loads(text)
        if "source" not in data:
            data["source"] = "openai"
        return data

    except Exception:
        return fallback