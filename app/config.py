import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "ADAPTIX Backend API"
    VERSION: str = "1.0.0"

    # Database configuration
    MYSQL_USER: str = os.getenv("MYSQL_USER", "admin")
    MYSQL_PASSWORD: str = os.getenv("MYSQL_PASSWORD", "Adaptix123")
    MYSQL_HOST: str = os.getenv("MYSQL_HOST", "database-1.cchiwyswqqv7.us-east-1.rds.amazonaws.com")
    MYSQL_PORT: str = os.getenv("MYSQL_PORT", "3306")
    MYSQL_DB: str = os.getenv("MYSQL_DB", "adaptix_db")

    USE_SQLITE_FALLBACK: bool = os.getenv("USE_SQLITE_FALLBACK", "True").lower() == "true"
    SQLITE_DB_PATH: str = os.getenv("SQLITE_DB_PATH", "./adaptix.db")

    @property
    def DATABASE_URL(self) -> str:
        return (
            f"mysql+pymysql://{self.MYSQL_USER}:"
            f"{self.MYSQL_PASSWORD}@"
            f"{self.MYSQL_HOST}:"
            f"{self.MYSQL_PORT}/"
            f"{self.MYSQL_DB}"
        )


    JWT_SECRET_KEY: str = os.getenv(
        "JWT_SECRET_KEY",
        "adaptix_super_secret_key_2026"
    )
    JWT_REFRESH_SECRET_KEY: str = os.getenv(
        "JWT_REFRESH_SECRET_KEY",
        "adaptix_super_refresh_secret_key_2026"
    )

    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    COOKIE_SECURE: bool = os.getenv(
        "COOKIE_SECURE", "False"
    ).lower() == "true"
    COOKIE_SAMESITE: str = "lax"

    class Config:
        case_sensitive = True

settings = Settings()