from sqlalchemy.orm import Session

from pharma_supplier.db.models.sitemap_item import SitemapItem
from pharma_supplier.schemas.sitemap_item import SitemapItemCreate


class SitemapItemRepository:
    """
    Data access layer for :class:`SitemapItem` entities.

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

    def create(self, data: SitemapItemCreate) -> SitemapItem:
        """
        Create and persist a new sitemap_item.

        Parameters
        ----------
        data : SitemapItemCreate
            Validated payload containing the fields for the new sitemap_item
            (sitemap_id, url, etc.).

        Returns
        -------
        SitemapItem
            The newly created sitemap_item, refreshed from the database so
            that server-generated values (e.g. ``item_id``) are
            populated.

        Raises
        ------
        sqlalchemy.exc.IntegrityError
            If the insert violates a database constraint.
        sqlalchemy.exc.SQLAlchemyError
            If the commit fails for any other database-related reason.
        """

        sitemap = SitemapItem(**data.model_dump(mode="json"))
        self._session.add(sitemap)
        self._session.commit()
        self._session.refresh(sitemap)
        return sitemap

    def get(self, item_id: int) -> SitemapItem | None:
        """
        Query a sitemap_item by its item_id.

        Parameters
        ----------
        item_id : int
            The id of the sitemap_item to be queried.

        Returns
        -------
        SitemapItem or None
            The sitemap_item queried in case it exists and None otherwise.

        Raises
        ------
        sqlalchemy.exc.SQLAlchemyError
            If the commit fails for any database-related reason.
        """

        return self._session.get(SitemapItem, item_id)