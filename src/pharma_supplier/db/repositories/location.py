from sqlalchemy.orm import Session

from pharma_supplier.db.models.location import Location
from pharma_supplier.schemas.location import LocationCreate


class LocationRepository:
    """
    Data access layer for :class:`Location` entities.

    Encapsulates persistence logic so that callers (services, API routes)
    do not interact with the SQLAlchemy session directly.

    Parameters
    ----------
    session : sqlalchemy.orm.Session
        Active database session used for all operations. The repository
        does not create or close the session; its lifecycle is managed by
        the caller.

    Attributes
    ----------
    _session : sqlalchemy.orm.Session
        The session bound to this repository instance.

    Notes
    -----
    Each write method commits the transaction immediately. If you need to
    group several operations into a single transaction, consider moving
    the commit responsibility to a unit-of-work or service layer.
    """

    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, data: LocationCreate) -> Location:
        """
        Create and persist a new location.

        Parameters
        ----------
        data : LocationCreate
            Validated payload containing the fields for the new location
            (city, state, latitude, longitude, zipcode).

        Returns
        -------
        Location
            The newly created location, refreshed from the database so
            that server-generated values (e.g. ``location_id``) are
            populated.

        Raises
        ------
        sqlalchemy.exc.IntegrityError
            If the insert violates a database constraint.
        sqlalchemy.exc.SQLAlchemyError
            If the commit fails for any other database-related reason.
        """

        loc = Location(**data.model_dump(mode="json"))
        self._session.add(loc)
        self._session.commit()
        self._session.refresh(loc)
        return loc