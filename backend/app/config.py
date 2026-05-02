from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "sqlite:///./makeflow.db"
    redis_url: str = "redis://localhost:6379/0"
    frontend_origin: str = "http://localhost:3000"
    heartbeat_timeout_seconds: int = 120

    class Config:
        env_file = ".env"


settings = Settings()
