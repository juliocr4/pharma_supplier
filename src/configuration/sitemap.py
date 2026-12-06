from pydantic_settings import SettingsConfigDict
from pydantic import BaseModel
from pathlib import Path
import yaml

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

sitemap_settings = SitemapSettings.from_yaml("configs/web_scraping/sitemap_config.yaml")