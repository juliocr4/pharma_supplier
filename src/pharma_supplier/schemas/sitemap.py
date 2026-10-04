from __future__ import annotations
from pydantic import BaseModel, ConfigDict, field_validator, TypeAdapter, HttpUrl
from urllib.parse import urlsplit, urlunsplit

_http_url = TypeAdapter(HttpUrl)


class SitemapCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    website_id: int
    url: str
    founded_in_robots: bool

    @field_validator("url", mode="before")
    @classmethod
    def normalize_url(cls, value: object) -> str:
        if not isinstance(value, str):
            raise ValueError("url must be a string")

        value = value.strip()
        if "://" not in value:
            value = f"https://{value}"

        url = _http_url.validate_python(value)
        parts = urlsplit(str(url))

        host = (parts.hostname or "")
        if not host:
            raise ValueError("invalid host")

        return str(urlunsplit(parts))