from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, TypeAdapter, field_validator
_http_url = TypeAdapter(HttpUrl)

from urllib.parse import urlsplit


class WebsiteCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    root_url: str
    store_name: str | None = Field(default=None, max_length=255)

    @field_validator("root_url", mode="before")
    @classmethod
    def normalize_root_url(cls, value: object) -> str:
        if not isinstance(value, str):
            raise ValueError("root_url must be a string")

        value = value.strip()
        if "://" not in value:
            value = f"https://{value}"

        url = _http_url.validate_python(value)
        parts = urlsplit(str(url))

        host = (parts.hostname or "")
        if not host:
            raise ValueError("invalid host")

        return f"{parts.scheme}://{host}"

    @field_validator("store_name")
    @classmethod
    def empty_store_name_to_none(cls, value: str | None) -> str | None:
        return value or None


class WebsiteUpdate(BaseModel):
    verified_url: str