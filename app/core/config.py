from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./book.db"
    naver_client_id: str | None = None
    naver_client_secret: str | None = None


settings = Settings()
