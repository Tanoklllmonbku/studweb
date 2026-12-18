from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "StudApp"
    debug: bool = False

    # Swagger UI (/docs), ReDoc (/redoc) и /openapi.json. В продакшене лучше отключить.
    docs_enabled: bool = True

    # SQLite для локальной разработки; для PostgreSQL:
    # postgresql+psycopg://user:password@localhost:5432/studapp
    database_url: str = "sqlite:///./studapp.db"

    model_config = SettingsConfigDict(env_file=".env", env_prefix="STUDAPP_", extra="ignore")


settings = Settings()
