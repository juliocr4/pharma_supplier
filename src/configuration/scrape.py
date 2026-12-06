from pydantic_settings import SettingsConfigDict
from pydantic import BaseModel
from pathlib import Path
import yaml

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

scrape_settings = ScrapeSettings.from_yaml("configs/web_scraping/scrape_config.yaml")