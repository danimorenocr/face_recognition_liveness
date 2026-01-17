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

    class Config:
        env_file = ".env"


settings = Settings()