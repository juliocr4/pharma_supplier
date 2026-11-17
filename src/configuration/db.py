from pydantic_settings import BaseSettings, SettingsConfigDict

class DBSettings(BaseSettings):
    host: str = "localhost"
    name: str = "postgres"
    user: str = "postgres"
    password: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="DB_",
        extra="ignore",
    )

db_settings = DBSettings()