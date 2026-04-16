from typing import Literal, Optional
from pydantic import BaseModel, Field

AgeGroup = Literal["child", "adult", "elderly"]
HealthCondition = Literal["none", "asthma", "heart_disease"]
RiskLevel = Literal["Safe", "Caution", "Harmful", "Hazardous"]
Intent = Literal["outdoor_safety", "exercise", "mask", "school", "commute", "general"]


class UserProfile(BaseModel):
    age_group: AgeGroup
    health_condition: HealthCondition = "none"


class LocationQuery(BaseModel):
    city: Optional[str] = None
    pincode: Optional[str] = None
    country_code: str = "IN"


class AdviceRequest(BaseModel):
    location: LocationQuery
    profile: UserProfile


class QueryRequest(AdviceRequest):
    query: str = Field(min_length=2)


class PollutantValue(BaseModel):
    name: str
    value: float
    unit: str


class AQISummary(BaseModel):
    aqi_score: int
    category: str
    risk_level: RiskLevel
    explanation: str
    recommendations: list[str]
    alerts: list[str]
    pollutants: list[PollutantValue]
    dominant_pollutant: str
    source: str
    location_name: str
    coordinates: dict


class HeatmapPoint(BaseModel):
    latitude: float
    longitude: float
    location_name: str
    pm25: float
    category: str
    risk_level: RiskLevel


class ForecastPoint(BaseModel):
    timestamp: str
    predicted_aqi: int
    category: str


class ForecastResponse(BaseModel):
    method: str
    rmse_estimate: float
    best_hour_to_go_outside: str
    points: list[ForecastPoint]


class QueryResponse(BaseModel):
    intent: Intent
    answer: str
    follow_up: str
    advisory: AQISummary