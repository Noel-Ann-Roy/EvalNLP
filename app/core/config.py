from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "EvalNLP"
    debug: bool = True

    database_url: str = "sqlite:///./evalnlp.db"

    # IMPORTANT: this default is fine for local dev only. For any real deployment,
    # set SECRET_KEY in a .env file to a long random string instead.
    secret_key: str = "dev-only-secret-change-this-in-production"
    jwt_algorithm: str = "HS256"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()