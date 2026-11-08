from __future__ import annotations
from pydantic import BaseModel, ConfigDict, field_validator, TypeAdapter, HttpUrl
from urllib.parse import urlsplit, urlunsplit

_http_url = TypeAdapter(HttpUrl)


class SitemapItemCreate(BaseModel):
    """
    Validated payload for creating an item record.

    Attributes
    ----------
    sitemap_id : int
        The id of the sitemap containing this item.
    website_id : int
        The id of the website containing this item.
    url : str
        True URL pointing to the item.
    item_id : int
        The id of the item itself.
    """

    model_config = ConfigDict(str_strip_whitespace=True)

    sitemap_id: int
    website_id: int
    url: str
    item_id: int

    @field_validator("url", mode="before")
    @classmethod
    def normalize_url(cls, value: object) -> str:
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