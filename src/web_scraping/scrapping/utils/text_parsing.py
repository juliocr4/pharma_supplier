from urllib.parse import urljoin, urlsplit, urlunsplit
import html as html_lib
import re

#TODO: Put this in a yaml config file
URL_LIKE_RE = re.compile(r"^(?:https?:)?//|^/|^#", re.IGNORECASE)

def parse_price(value : bool | int | float | str | None) -> float | None:
    """
    Parse numbers and messy price strings ('12.990', '$ 12.990,50', '12,5').

    Parameters
    ----------
    value : bool | int | float | str | None
        The price's value to be parsed.

    Returns
    -------
    float | None
        The parsed price.
    """

    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value) if value >= 0 else None

    s = re.sub(r"[^\d.,]", "", str(value))
    if not s:
        return None

    if "," in s and "." in s:  # the last separator is the decimal one
        decimal = "," if s.rfind(",") > s.rfind(".") else "."
        thousands = "." if decimal == "," else ","
        s = s.replace(thousands, "").replace(decimal, ".")
    elif "," in s or "." in s:
        sep = "," if "," in s else "."
        parts = s.split(sep)
        # '1.234.567' or '12.990' (COP has no cents) -> thousands; '12.99' / '12,5' -> decimal
        is_thousands = len(parts) > 2 or (len(parts[1]) == 3 and parts[0] not in ("", "0"))
        s = "".join(parts) if is_thousands else ".".join(parts)
    try:
        return float(s)
    except ValueError:
        return None


def clean_text(value) -> str | None:
    """
    Strings and numbers -> one-line text with HTML entities decoded; anything else -> None.

    Parameters
    ----------
    value
        The text to be decoded.

    Returns
    -------
    str | None
        The decoded text.
    """

    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        return None
    text = " ".join(html_lib.unescape(str(value)).split())
    return text or None


def non_url_text(value) -> str | None:
    """
    Like clean_text, but rejects URL-looking values (so an @id URL isn't used as a sku).

    Parameters
    ----------
    value
        The value to be decoded.

    Returns
    -------
    str | None
        The decoded text.
    """

    text = clean_text(value)
    return None if text is None or URL_LIKE_RE.match(text) else text


def clean_url(value: list | dict | str, base: str) -> str | None:
    """
    Absolute http(s) URL without fragment, or None. Accepts str, {'@id'|'url': ...} or a list.

    Parameters
    ----------
    value : list | dict | str
        The object in which search for an URL.
    base : str
        The base URL i.e. the website's URL

    Returns
    -------
    str | None
        The possible product's URL. None in case value's type is different, looks like and URL, starts with #
        hasn't 'https' or 'http'.
    """

    if isinstance(value, list):
        value = value[0] if value else None
    if isinstance(value, dict):
        value = value.get("@id") or value.get("url")
    if not isinstance(value, str):
        return None
    value = value.strip()
    if not URL_LIKE_RE.match(value) or value.startswith("#"):
        return None
    parts = urlsplit(urljoin(base, value))
    if parts.scheme not in ("http", "https") or not parts.netloc:
        return None
    return urlunsplit(parts._replace(fragment=""))

#TODO: Incomplete docstring
def deref(value : dict, by_id: dict[str, dict]):
    """
    Resolve {'@id': '...#organization'} references to the node they point to (Yoast, WooCommerce).

    Parameters
    ----------
    value : dict
        The dictionary to be
    """

    if isinstance(value, dict) and "name" not in value:
        ref = value.get("@id")
        if isinstance(ref, str) and ref in by_id:
            return by_id[ref]
    return value

#TODO: Incomplete docstring
def name_of(value, by_id: dict[str, dict]) -> str | None:
    """
    Name from 'Acme' | {'name': 'Acme'} | {'@id': ref} | [any of those].



    """
    value = deref(value, by_id)
    if isinstance(value, list):
        return next((n for n in (name_of(v, by_id) for v in value) if n), None)
    if isinstance(value, dict):
        return clean_text(value.get("name"))
    return clean_text(value)


def lower_keys(node: dict) -> dict:
    """
    {'@id': ..., 'productID': ...} -> {'id': ..., 'productid': ...}: tolerant of '@' and case.

    Parameters
    ----------
    node : dict
        A node's dictionary.

    Returns
    -------
    dict
        A new dictionary with all its keys in lower form and without the prefix @
    """

    return {str(k).lstrip("@").lower(): v for k, v in node.items()}