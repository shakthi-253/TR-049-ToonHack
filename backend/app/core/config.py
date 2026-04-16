from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Hyperlocal Air Quality Health Risk Translator"
    openaq_base_url: str = "https://api.openaq.org/v3"
    open_meteo_geocode_url: str = "https://geocoding-api.open-meteo.com/v1/search"
    open_meteo_air_url: str = "https://air-quality-api.open-meteo.com/v1/air-quality"
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()