from functools import lru_cache

from pydantic.v1 import AnyHttpUrl, BaseSettings


class Settings(BaseSettings):
    app_name: str = "Fal.ai Content Generation Service"
    database_url: str = "postgresql+asyncpg://user:password@db:5432/dbname"
    fal_api_key: str = "changeme"

    fal_base_url: AnyHttpUrl = AnyHttpUrl("https://queue.fal.run", scheme="https")

    rate_limit_per_minute: int = 10
    rate_limit_block_seconds: int = 60

    image_endpoint: str = "fal-ai/flowedit"
    video_endpoint: str = "fal-ai/wan-25-preview/image-to-video"

    log_file: str = "logs/app.log"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()

