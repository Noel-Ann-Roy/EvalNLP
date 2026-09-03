from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "EvalNLP"
    debug: bool = True

    # Will be used later once we add the DB
    database_url: str = "sqlite:///./evalnlp.db"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()