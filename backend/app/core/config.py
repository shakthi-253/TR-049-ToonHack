from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Hyperlocal Air Quality Health Risk Translator"
    cors_origins: str = "http://127.0.0.1:5173,http://localhost:5173"

    openai_api_key: str = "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"
    openai_model: str = "gpt-4.1-mini"

    open_meteo_geocode_url: str = "https://geocoding-api.open-meteo.com/v1/search"
    open_meteo_air_url: str = "https://air-quality-api.open-meteo.com/v1/air-quality"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()