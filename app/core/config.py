from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "SignalStream"
    database_url: str = "postgresql+asyncpg://signalstream:signalstream@localhost:5433/signalstream"
    redis_url: str = "redis://localhost:6380/0"
    api_key: str = "signalstream-local-key"
    rate_limit_per_minute: int = 120
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
