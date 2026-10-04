from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class RobotCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    website_id: int
    url: str = ""
    found_robots: bool = False
    filename: str = ""
    status_code: int | None = None
    error: str = ""