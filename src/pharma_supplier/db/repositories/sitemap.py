from sqlalchemy.orm import Session

from pharma_supplier.db.models.sitemap import Sitemap
from pharma_supplier.schemas.sitemap import SitemapCreate


class SitemapRepository:
    """
    Data access layer for :class:`Sitemap` entities.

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

    def create(self, data: SitemapCreate) -> Sitemap:
        """
        Create and persist a new sitemap.

        Parameters
        ----------
        data : SitemapCreate
            Validated payload containing the fields for the new sitemap
            (sitemap_id, url, etc.).

        Returns
        -------
        Sitemap
            The newly created sitempa, refreshed from the database so
            that server-generated values (e.g. ``sitemap_id``) are
            populated.

        Raises
        ------
        sqlalchemy.exc.IntegrityError
            If the insert violates a database constraint.
        sqlalchemy.exc.SQLAlchemyError
            If the commit fails for any other database-related reason.
        """

        sitemap = Sitemap(**data.model_dump(mode="json"))
        self._session.add(sitemap)
        self._session.commit()
        self._session.refresh(sitemap)
        return sitemap

    def get(self, sitemap_id: int) -> Sitemap | None:
        """
        Query a sitemap by its sitemap_id.

        Parameters
        ----------
        sitemap_id : int
            The id of the robot to be queried.

        Returns
        -------
        Sitemap or None
            The sitemap queried in case it exists and None otherwise.

        Raises
        ------
        sqlalchemy.exc.SQLAlchemyError
            If the commit fails for any database-related reason.
        """

        return self._session.get(Sitemap, sitemap_id)