from pydantic_settings import SettingsConfigDict
from pydantic import BaseModel
from pathlib import Path
import yaml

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

sitemap_crawler_settings = SitemapCrawlerSettings.from_yaml("configs/web_scraping/sitemap_crawler_config.yaml")