from pydantic_settings import SettingsConfigDict
from pydantic import BaseModel
from pathlib import Path
import yaml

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

robot_settings = RobotSettings.from_yaml("configs/web_scraping/robot_config.yaml")