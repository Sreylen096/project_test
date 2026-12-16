from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    # MongoDB Configuration
    MONGO_HOST: str = "localhost"
    MONGO_PORT: int = 27017
    MONGO_DB_NAME: str = "cis"

    # JWT Configuration
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Rate Limiting Configuration
    LOGIN_RATE_LIMIT: str = "5/minute"
    REGISTER_RATE_LIMIT: str = "3/minute"
    FORGOT_PASSWORD_RATE_LIMIT: str = "3/hour"
    RESET_PASSWORD_RATE_LIMIT: str = "5/hour"
    DEFAULT_RATE_LIMIT: str = "30/minute"
    DOCS_SESSION_SECRET: str

    # API Key Configuration
    API_KEY: str
    API_KEY_DOC: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()