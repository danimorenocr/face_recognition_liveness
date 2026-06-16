from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", case_sensitive=True)

    # Database
    DISCOVERY_MODE: str = "local"
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost/face_auth"

    # Liveness
    EMBEDDING_THRESHOLD: float = 0.65
    MIN_FRAMES: int = 3
    MAX_FRAMES: int = 10

    # Consul
    CONSUL_HOST: str = "localhost"
    CONSUL_PORT: int = 8500
    SERVICE_NAME: str = "liveness-service"
    SERVICE_HOST: str = "localhost"
    SERVICE_PORT: int = 8000

settings = Settings()