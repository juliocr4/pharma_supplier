from pydantic_settings import BaseSettings, SettingsConfigDict


class SODASettings(BaseSettings):
    token : str
    keyid : str
    keysecret : str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="SODA_",
        extra="ignore",
    )

soda_auth = SODASettings()