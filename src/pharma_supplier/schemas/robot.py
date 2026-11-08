from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class RobotCreate(BaseModel):
    """
    Validated payload for creating a robot record.

    Attributes
    ----------
    website_id : int
        The id of the website owner of this robot.
    url : str
        URL pointing to the robots.txt file.
    found_robots : bool
        True if the robots.txt was found and false otherwise.
    filename : Str
        The file's name containing the robots.txt.
    status_code : int
        The status code of the request.
    error : str
        The message in case the request fail
    """

    model_config = ConfigDict(str_strip_whitespace=True)

    website_id: int
    url: str = ""
    found_robots: bool = False
    filename: str = ""
    status_code: int | None = None
    error: str = ""