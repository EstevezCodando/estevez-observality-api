from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+asyncpg://obs_user:secret@db:5432/observability"
    secret_key: str = "change-me"
    access_token_expire_minutes: int = 1440

    admin_username: str = "admin"
    admin_password_hash: str = ""  # bcrypt hash — set via ADMIN_PASSWORD_HASH env var

    allowed_origins: str = "https://estevezalvarez.com"

    geoip_db_path: str = ""  # optional MaxMind GeoLite2 path


settings = Settings()
