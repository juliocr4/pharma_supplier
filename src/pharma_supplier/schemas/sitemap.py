from __future__ import annotations
from pydantic import BaseModel, ConfigDict, field_validator, TypeAdapter, HttpUrl
from urllib.parse import urlsplit, urlunsplit

_http_url = TypeAdapter(HttpUrl)


class SitemapCreate(BaseModel):
    """
    Validated payload for creating a sitemap record.

    Attributes
    ----------
    website_id : int
        The id of the website.
    url : str
        URL pointing to the sitemap.
    founded_in_robots : bool
        True if it was found in robot.txt and False if it was guessed..
    """
    model_config = ConfigDict(str_strip_whitespace=True)

    website_id: int
    url: str
    founded_in_robots: bool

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