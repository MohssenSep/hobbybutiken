from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://hobby:hobby@db:5432/hobbyshop"
    jwt_secret: str = "change-me-local-development-only"
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 60 * 24
    cors_origins: str = "http://localhost:8080"
    admin_email: str = "admin@example.com"
    admin_password: str = "Admin123!"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
