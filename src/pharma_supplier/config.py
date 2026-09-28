from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import BaseModel
from typing import Dict
from pathlib import Path
import yaml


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

class APIKeysSettings(BaseSettings):
    exa_key: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="API_",
        extra="ignore",
    )

api_keys = APIKeysSettings()

class ExaItem(BaseModel):
    type: str
    additionalProperties: bool
    required: list[str]
    properties: Dict[str, Dict[str, str]]

class ExaStore(BaseModel):
    type: str
    items: ExaItem

class ExaSchemaConfig(BaseModel):
    type: str
    additionalProperties: bool
    required: list[str]
    properties: Dict[str, ExaStore]

class ExaSettings(BaseModel):
    query: str
    output_schema: ExaSchemaConfig

    model_config = SettingsConfigDict(
        env_nested_delimiter="__",  # Enables API__DATABASE__PASSWORD env vars
        env_prefix="EXA_",
    )

    @classmethod
    def from_yaml(cls, yaml_path: Path | str) -> "ExaSettings":
        """Load settings from a YAML file."""
        with open(yaml_path, "r", encoding="utf-8") as f:
            raw_data = yaml.safe_load(f) or {}
        return ExaSettings.model_validate(raw_data)

exa_settings = ExaSettings.from_yaml("exa_config.yaml")
