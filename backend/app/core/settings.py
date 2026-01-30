from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # MongoDB
    mongodb_url: str = ""
    database_name: str = "FreshMart"

    # Cosmos DB
    cosmos_mongo_url: str = ""

    # JWT
    secret_key: str = "change-this-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # API
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    debug: bool = True

    # CORS
    allowed_origins: str = "http://localhost:5173,http://localhost:5174,http://localhost:3000"

    class Config:
        env_file = ".env"
