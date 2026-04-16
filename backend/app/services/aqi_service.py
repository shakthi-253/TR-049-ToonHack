from __future__ import annotations
import math
import httpx
from app.core.config import settings

BP = {
    "pm2_5": [
        (0, 30, 0, 50),
        (31, 60, 51, 100),
        (61, 90, 101, 200),
        (91, 120, 201, 300),
        (121, 250, 301, 400),
        (251, 500, 401, 500),
    ],
    "nitrogen_dioxide": [
        (0, 40, 0, 50),
        (41, 80, 51, 100),
        (81, 180, 101, 200),
        (181, 280, 201, 300),
        (281, 400, 301, 400),
        (401, 1000, 401, 500),
    ],
    "ozone": [
        (0, 50, 0, 50),
        (51, 100, 51, 100),
        (101, 168, 101, 200),
        (169, 208, 201, 300),
        (209, 748, 301, 400),
        (749, 1000, 401, 500),
    ],
}

RISK = [
    (0, 50, "Safe"),
    (51, 100, "Caution"),
    (101, 200, "Harmful"),
    (201, 500, "Hazardous"),
]

CATEGORY = [
    (0, 50, "Good"),
    (51, 100, "Satisfactory"),
    (101, 200, "Moderate"),
    (201, 300, "Poor"),
    (301, 400, "Very Poor"),
    (401, 500, "Severe"),
]


def sub_index(pollutant: str, value: float) -> int:
    for bp_lo, bp_hi, i_lo, i_hi in BP[pollutant]:
        if bp_lo <= value <= bp_hi:
            return round(((i_hi - i_lo) / (bp_hi - bp_lo)) * (value - bp_lo) + i_lo)
    return 500


def category_for_aqi(aqi: int) -> str:
    for lo, hi, name in CATEGORY:
        if lo <= aqi <= hi:
            return name
    return "Severe"


def risk_for_aqi(aqi: int) -> str:
    for lo, hi, name in RISK:
        if lo <= aqi <= hi:
            return name
    return "Hazardous"


class AQIService:
    async def current_and_forecast(self, latitude: float, longitude: float) -> dict:
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": "pm2_5,nitrogen_dioxide,ozone",
            "hourly": "pm2_5,nitrogen_dioxide,ozone",
            "forecast_days": 2,
            "timezone": "auto",
        }
        async with httpx.AsyncClient(timeout=20) as client:
            resp = await client.get(settings.open_meteo_air_url, params=params)
            resp.raise_for_status()
            return resp.json()

    def summarize(self, payload: dict, location_name: str, coordinates: dict, profile: dict) -> dict:
        current = payload["current"]
        pm25 = float(current.get("pm2_5") or 0)
        no2 = float(current.get("nitrogen_dioxide") or 0)
        o3 = float(current.get("ozone") or 0)

        indexes = {
            "PM2.5": sub_index("pm2_5", pm25),
            "NO2": sub_index("nitrogen_dioxide", no2),
            "O3": sub_index("ozone", o3),
        }

        dominant, aqi = max(indexes.items(), key=lambda item: item[1])
        category = category_for_aqi(aqi)
        risk_level = risk_for_aqi(aqi)

        return {
            "aqi_score": int(aqi),
            "category": category,
            "risk_level": risk_level,
            "explanation": self._explanation(aqi, dominant, profile),
            "recommendations": self._recommendations(aqi, profile),
            "alerts": self._alerts(aqi, profile, dominant),
            "pollutants": [
                {"name": "PM2.5", "value": pm25, "unit": "µg/m³"},
                {"name": "NO2", "value": no2, "unit": "µg/m³"},
                {"name": "O3", "value": o3, "unit": "µg/m³"},
            ],
            "dominant_pollutant": dominant,
            "source": "Open-Meteo forecast + CPCB-style AQI breakpoints",
            "location_name": location_name,
            "coordinates": coordinates,
        }

    def forecast(self, payload: dict) -> dict:
        hourly = payload["hourly"]
        times = hourly["time"][:24]
        pms = hourly["pm2_5"][:24]
        no2s = hourly["nitrogen_dioxide"][:24]
        o3s = hourly["ozone"][:24]

        raw_scores = []
        for pm25, no2, o3 in zip(pms, no2s, o3s):
            score = max(
                sub_index("pm2_5", float(pm25 or 0)),
                sub_index("nitrogen_dioxide", float(no2 or 0)),
                sub_index("ozone", float(o3 or 0)),
            )
            raw_scores.append(score)

        predicted = []
        for i in range(len(raw_scores)):
            start = max(0, i - 2)
            window = raw_scores[start:i + 1]
            pred = round(sum(window) / len(window))
            predicted.append(pred)

        residuals = [raw_scores[i] - predicted[i] for i in range(len(raw_scores))]
        rmse = math.sqrt(sum(r * r for r in residuals) / len(residuals)) if residuals else 0
        best_idx = predicted.index(min(predicted)) if predicted else 0

        return {
            "method": "3-point moving average over pollutant-derived AQI sub-indices",
            "rmse_estimate": round(rmse, 2),
            "best_hour_to_go_outside": times[best_idx] if times else "N/A",
            "points": [
                {"timestamp": t, "predicted_aqi": p, "category": category_for_aqi(p)}
                for t, p in zip(times, predicted)
            ],
        }

    async def nearby_points(self, latitude: float, longitude: float) -> list[dict]:
        offsets = [(0, 0), (0.05, 0.05), (-0.05, 0.03), (0.03, -0.05), (-0.04, -0.04)]
        points = []

        async with httpx.AsyncClient(timeout=20) as client:
            for idx, (lat_off, lon_off) in enumerate(offsets):
                params = {
                    "latitude": latitude + lat_off,
                    "longitude": longitude + lon_off,
                    "current": "pm2_5,nitrogen_dioxide,ozone",
                    "timezone": "auto",
                }
                resp = await client.get(settings.open_meteo_air_url, params=params)
                resp.raise_for_status()
                data = resp.json().get("current", {})
                pm25 = float(data.get("pm2_5") or 0)
                aqi = sub_index("pm2_5", pm25)

                points.append({
                    "latitude": round(latitude + lat_off, 4),
                    "longitude": round(longitude + lon_off, 4),
                    "location_name": f"Nearby point {idx + 1}",
                    "pm25": pm25,
                    "category": category_for_aqi(aqi),
                    "risk_level": risk_for_aqi(aqi),
                })

        return points

    def _recommendations(self, aqi: int, profile: dict) -> list[str]:
        age_group = profile["age_group"]
        condition = profile["health_condition"]

        if aqi <= 50:
            base = [
                "Outdoor activity is generally okay.",
                "Keep windows open if indoor air feels fresh.",
            ]
        elif aqi <= 100:
            base = [
                "Reduce prolonged outdoor exertion if you are sensitive.",
                "Carry water and monitor symptoms.",
            ]
        elif aqi <= 200:
            base = [
                "Limit outdoor exercise and shift walks to lower-pollution hours.",
                "Use a well-fitted mask in traffic-heavy areas.",
            ]
        else:
            base = [
                "Avoid strenuous outdoor activity.",
                "Stay indoors with filtered air when possible.",
            ]

        if age_group == "child":
            base.append("Prefer indoor play if air quality worsens during the day.")
        if age_group == "elderly":
            base.append("Keep medicines and emergency contacts nearby.")
        if condition == "asthma":
            base.append("Carry your inhaler and avoid exposure peaks.")
        if condition == "heart_disease":
            base.append("Avoid heavy exertion and monitor chest discomfort or breathlessness.")

        return base[:4]

    def _alerts(self, aqi: int, profile: dict, dominant: str) -> list[str]:
        alerts = []
        if aqi > 100:
            alerts.append(f"{dominant} is driving today’s health risk.")
        if profile["health_condition"] != "none":
            alerts.append("You are in a sensitive group, so take earlier precautions than the general public.")
        if aqi > 200:
            alerts.append("Outdoor workouts should be postponed.")
        return alerts

    def _explanation(self, aqi: int, dominant: str, profile: dict) -> str:
        sensitivity = (
            "extra sensitive"
            if profile["health_condition"] != "none" or profile["age_group"] != "adult"
            else "generally healthy"
        )

        if aqi <= 50:
            return f"Air quality is relatively clean right now. {dominant} is the main pollutant, but levels are low for most people, including {sensitivity} groups."
        if aqi <= 100:
            return f"Air quality is acceptable, but {dominant} may irritate sensitive people. If you are {sensitivity}, reduce long outdoor exposure."
        if aqi <= 200:
            return f"Air pollution can trigger coughing, breathing discomfort, or fatigue. {dominant} is high enough to affect even some healthy people, and sensitive groups may feel effects earlier."
        return f"Air pollution is high enough to create a strong health risk. {dominant} is at a level where outdoor exposure should be minimized, especially for {sensitivity} groups."