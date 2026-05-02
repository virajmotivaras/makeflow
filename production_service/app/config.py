from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    unit_code: str = ""
    unit_name: str = "Auto Production Unit"
    unit_city: str = "Pune"
    unit_latitude: float = 18.5204
    unit_longitude: float = 73.8567
    unit_capabilities: str = "shirt,trouser,uniform"
    unit_max_daily_capacity: int = 20
    production_api_url: str = "http://production-unit:8000"
    production_public_url: str = "http://localhost:18101"
    central_api_url: str = "http://backend:8000"
    local_db_path: str = "/data/production.db"


settings = Settings()
