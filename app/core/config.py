import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:postgres@localhost/face_auth"
    )
    EMBEDDING_THRESHOLD: float = 0.65
    MIN_FRAMES: int = 3
    MAX_FRAMES: int = 10
    
    # Consul Configuration
    CONSUL_HOST: str = "localhost"
    CONSUL_PORT: int = 8500
    SERVICE_NAME: str = "liveness-service"
    SERVICE_HOST: str = "localhost"
    SERVICE_PORT: int = 8000

    class Config:
        env_file = ".env"


settings = Settings()