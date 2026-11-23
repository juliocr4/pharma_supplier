from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, TypeAdapter, field_validator
_http_url = TypeAdapter(HttpUrl)

from urllib.parse import urlsplit


class WebsiteCreate(BaseModel):
    """
    Validated payload for creating a website record.

    Attributes
    ----------
    root_url : str
        The URL of the root of the website.
    store_name : str
        Name of the store
    """

    model_config = ConfigDict(str_strip_whitespace=True)

    root_url: str
    store_name: str | None = Field(default=None, max_length=255)

    @field_validator("root_url", mode="before")
    @classmethod
    def normalize_root_url(cls, value: object) -> str:
        """
        Validates tha the URL is of type string, adds https:// in case is missing

        Parameters
        ----------
        v : decimal.Decimal or None
            Value of the field being validated.

        Returns
        -------
        v or None
            The value in case it's positive or None. ``None`` is accepted.

        Raises
        ------
        ValueError
            If the host is invalid.
        """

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

    city: str | None
    state: str | None