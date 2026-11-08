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

class RobotSettings(BaseModel):
    OUTPUT_DIR : str
    TIMEOUT : list[int]
    MAX_WORKERS : int
    USER_AGENT : str

    model_config = SettingsConfigDict(
        env_nested_delimiter="__",  # Enables API__DATABASE__PASSWORD env vars
        env_prefix="ROBOT_",
    )

    @classmethod
    def from_yaml(cls, yaml_path: Path | str) -> "RobotSettings":
        """Load settings from a YAML file."""
        with open(yaml_path, "r", encoding="utf-8") as f:
            raw_data = yaml.safe_load(f) or {}
        return RobotSettings.model_validate(raw_data)

robot_settings = RobotSettings.from_yaml("robots_config.yaml")

class SitemapSettings(BaseModel):
    DEFAULT_SITEMAP_PATHS : list[str]
    TRY_DEFAULTS_WITHOUT_ROBOTS : bool

    model_config = SettingsConfigDict(
        env_nested_delimiter="__",  # Enables API__DATABASE__PASSWORD env vars
        env_prefix="SITEMAP_",
    )

    @classmethod
    def from_yaml(cls, yaml_path: Path | str) -> "SitemapSettings":
        """Load settings from a YAML file."""
        with open(yaml_path, "r", encoding="utf-8") as f:
            raw_data = yaml.safe_load(f) or {}
        return SitemapSettings.model_validate(raw_data)

sitemap_settings = SitemapSettings.from_yaml("sitemap_config.yaml")

class SitemapCrawlerSettings(BaseModel):
    TIMEOUT : list[int]
    MAX_DEPTH : int
    USER_AGENT : str

    model_config = SettingsConfigDict(
        env_nested_delimiter="__",  # Enables API__DATABASE__PASSWORD env vars
        env_prefix="CRAWLER_",
    )

    @classmethod
    def from_yaml(cls, yaml_path: Path | str) -> "SitemapCrawlerSettings":
        """Load settings from a YAML file."""
        with open(yaml_path, "r", encoding="utf-8") as f:
            raw_data = yaml.safe_load(f) or {}
        return SitemapCrawlerSettings.model_validate(raw_data)

sitemap_crawler_settings = SitemapCrawlerSettings.from_yaml("sitemap_crawler_config.yaml")

class ScrapeSettings(BaseModel):
    PER_DOMAIN_CONCURRENCY : int
    MAX_CONNECTIONS : int
    MAX_RETRIES : int
    BACKOFF_BASE : float
    RETRY_STATUS : list
    BATCH_SIZE : int
    PRODUCT_TYPES : list[str]
    ORG_TYPES : list[str]
    NO_INVIMA_DIR : str
    ROW_FIELDS : list


    model_config = SettingsConfigDict(
        env_nested_delimiter="__",  # Enables API__DATABASE__PASSWORD env vars
        env_prefix="SCRAPE_",
    )

    @classmethod
    def from_yaml(cls, yaml_path: Path | str) -> "ScrapeSettings":
        """Load settings from a YAML file."""
        with open(yaml_path, "r", encoding="utf-8") as f:
            raw_data = yaml.safe_load(f) or {}
        return ScrapeSettings.model_validate(raw_data)

scrape_settings = ScrapeSettings.from_yaml("scrape_config.yaml")