from pharma_supplier.schemas import RobotCreate

from urllib.parse import urlsplit, urlunsplit
from dataclasses import dataclass
from typing import Tuple
from pathlib import Path
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from pharma_supplier.config import robot_settings


@dataclass
class FetchResult:
    """
    Dataclass for storing the robots.txt model and content.

    Attributes
    ----------
    robot : RobotCreate
        The pydantic's RobotCreate model.
    content : str
        The content of the robots.txt.
    """

    robot: RobotCreate
    content: str = ""

def candidate_bases(root_url: str) -> list[str]:
    """
    Take one URL that can contain 'www' or not and return a list of two URLs,
    one with the www prefix and one without it.

    Parameters
    ----------
    root_url : str
        The base URL.

    Returns
    -------
    list[str]
        The two versions of the URL.
    """

    parts = urlsplit(root_url)
    netloc = parts.netloc
    alt = netloc.removeprefix("www.") if netloc.startswith("www.") else f"www.{netloc}"
    return [
        urlunsplit((parts.scheme, netloc, "", "", "")),
        urlunsplit((parts.scheme, alt, "", "", "")),
    ]

def looks_like_robots(response: requests.Response) -> bool:
    """
    Check if the file looks like a robots.txt file verifying that its content type
    doesn't have 'html' anywhere and its head does not have '<html' neither '<!doctype'.

    Parameters
    ----------
    response : requests.Response
        The response of the request.

    Returns
    -------
    bool:
        If the response looks like it's a robots.txt file.
    """

    content_type = response.headers.get("Content-Type", "").lower()
    head = response.text[:500].lower()
    return "html" not in content_type and "<html" not in head and "<!doctype" not in head

def fetch_robots(session: requests.Session, website_id: int, root_url: str) -> FetchResult:
    """
    Get the robots.txt of a website.

    Parameters
    ----------
    session : requests.Session
        The session that'll be used for doing the requests.
    website_id : int
        ID of the website.
    root_url : str
        The URL of the website's root.

    Returns
    -------
    FetchResult
        Dataclass containing a RobotCreate model and the content of the robots.txt.
    """

    bases = candidate_bases(root_url)
    robot = RobotCreate(website_id=website_id, url=bases[0], found_robots=False)

    errors = []

    for base in bases:
        url = f"{base}/robots.txt"
        try:
            response = session.get(url, timeout=robot_settings.TIMEOUT)
            robot.status_code = response.status_code
        except requests.RequestException as exc:
            errors.append(f"{url}: {type(exc).__name__}: {exc}")
            continue

        robot.url = robot.url or base

        if response.status_code == 200 and looks_like_robots(response):
            robot.url = base
            robot.found_robots = True
            return FetchResult(robot = robot, content = response.text)

        errors.append(f"{url}: HTTP {response.status_code}")

    robot.error = " | ".join(errors)
    return FetchResult(robot = robot)

def save_robots(root_url: str, content: str) -> Tuple[Path,str]:
    """
    Writes the content of the robots.txt into a file.

    Parameters:
    -----------
    root_url: str
        The URL of the website's root.
    content: str
        The content of the robots.txt file.

    Returns
    -------
    Tuple[pathlib.Path, str]
        The path and the filename in which the robots.txt's content was saved.
    """

    filename = f"{urlsplit(root_url).hostname}.txt"
    path = robot_settings.OUTPUT_DIR / filename
    path.write_text(content, encoding="utf-8")
    return path, filename

def build_session() -> requests.Session:
    """
    Builds a requests's Session

    Returns
    -------
    requests.Session
        A requests's Session.
    """

    session = requests.Session()
    retry = Retry(
        total=2,
        backoff_factor=0.5,
        status_forcelist=(403, 429, 500, 502, 503, 504),
        respect_retry_after_header=True,
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retry, pool_maxsize=robot_settings.MAX_WORKERS)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    session.headers["User-Agent"] = robot_settings.USER_AGENT
    return session