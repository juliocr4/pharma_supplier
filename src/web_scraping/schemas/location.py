from __future__ import annotations
from pydantic import BaseModel, ConfigDict


class LocationCreate(BaseModel):
    """
    Validated payload for creating a location record.

    Attributes
    ----------
    city : str
        Name of the city.
    state : str
        Name of the state to which the city belongs to.
    latitude : float
        City's latitude in decimal form.
    longitude : float
        City's longitude in decimal form.
    """

    model_config = ConfigDict(str_strip_whitespace=True)

    city: str
    state: str
    latitude: float
    longitude: float