from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    host: str = "localhost"
    db_name: str = "postgres"
    db_user: str = "postgres"
    db_password: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="PH_",
        extra="ignore",
    )

settings = Settings()