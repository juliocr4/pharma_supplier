from typing import NamedTuple
from urllib.parse import urlsplit, urlunsplit
from pathlib import Path
import re

ROBOTS_DIR = Path(__file__).resolve().parents[3] / "robots"
DEFAULT_SITEMAP_PATHS = ("/sitemap.xml", "/sitemap_index.xml")
TRY_DEFAULTS_WITHOUT_ROBOTS = True
SITEMAP_DIRECTIVE = re.compile(r"^\s*sitemap\s*:\s*(\S+)", re.IGNORECASE | re.MULTILINE)


class RobotInfo(NamedTuple):
    """
    A simple model to store the robot data instead of the robot's model itself.
    If a rollback is triggered all active instances are marked as expired.

    Attributes
    ----------
    website_id : str
        The id of the website, Foreign key with pharma_supplier.websites.website_id.
    url : str
        The URL guessed for the robots.txt. ttps:www.website_url/robots.txt or http:website_url/robots.txt
    found_robots : bool
        If a robots.txt was found.
    filename : str
        The name of the file inside robots/ storing the robots.txt in case isn't found.
    """

    website_id: int
    url: str
    filename: str
    found_robots: bool


def extract_sitemap_urls(robots_text: str) -> list[str]:
    """
    Extract all the sitemap's URL inside the robots.txt

    Parameters
    ----------
    robots_text : str
        The content of the robots.txt.
    Returns
    -------
    list[str]
        List with the found sitemap's URLs
    """

    urls = []
    for match in SITEMAP_DIRECTIVE.finditer(robots_text):
        url = match.group(1)
        parts = urlsplit(url)
        if parts.scheme in ("http", "https") and parts.netloc:
            urls.append(url)
    return list(dict.fromkeys(urls))  # dedupe, keep order


def default_sitemap_urls(site_url: str) -> list[str]:
    """
    Build the sitemap's URLs by guessing using common locations.

    Parameters
    ----------
    site_url : str
        Website's URL.

    Returns
    -------
    list[str]
        List with the guessed URLs according to DEFAULT_SITEMAP_PATHS
    """

    parts = urlsplit(site_url)
    base = urlunsplit((parts.scheme, parts.netloc, "", "", ""))
    return [base + path for path in DEFAULT_SITEMAP_PATHS]


def read_robots(filename: str) -> str | None:
    """
    Read a stored robots.txt file.

    Parameters
    ----------
    filename : str
        Robot's filename without the full path.

    Returns
    -------
    str | None
        The content of the robots.txt file. None in case no one is found.
    """

    try:
        return (ROBOTS_DIR / filename).read_text(encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return None

def candidate_sitemaps(robot: RobotInfo) -> list[tuple[str, bool]]:
    """
    Get the extracted sitemap's URLs or the guessed ones in case no one
    was found.

    Parameters
    ----------
    robot : RobotInfo
        The RobotInfo class storing some data of the robot model.

    Returns
    -------
    list[tuple[str, bool]]
        List of tuples where the first element is a sitemap's URL and the second one
        is a boolean which says if the URL was found (True) or guessed (False)
    """

    text = read_robots(robot.filename) if robot.found_robots else None
    declared = extract_sitemap_urls(text) if text else []
    if declared:
        return [(url, True) for url in declared]
    return [(url, False) for url in default_sitemap_urls(robot.url)]