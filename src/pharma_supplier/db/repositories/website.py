from __future__ import annotations

from sqlalchemy.orm import Session

from pharma_supplier.db.models.website import Website
from pharma_supplier.schemas.website import WebsiteCreate, WebsiteUpdate



class WebsiteRepository:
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

    def create(self, data: WebsiteCreate) -> Website:
        """
        Create and persist a new website.

        Parameters
        ----------
        data : WebsiteCreate
            Validated payload containing the fields for the new website
            (website_id, url, etc.).

        Returns
        -------
        Website
            The newly created website, refreshed from the database so
            that server-generated values (e.g. ``website_id``) are
            populated.

        Raises
        ------
        sqlalchemy.exc.IntegrityError
            If the insert violates a database constraint.
        sqlalchemy.exc.SQLAlchemyError
            If the commit fails for any other database-related reason.
        """

        website = Website(**data.model_dump(mode="json"))
        self._session.add(website)
        self._session.commit()
        self._session.refresh(website)
        return website

    def get(self, website_id: int) -> Website | None:
        """
        Query a website by its website_id.

        Parameters
        ----------
        website_id : int
            The id of the website to be queried.

        Returns
        -------
        Website or None
            The website queried in case it exists and None otherwise.

        Raises
        ------
        sqlalchemy.exc.SQLAlchemyError
            If the commit fails for any database-related reason.
        """

        return self._session.get(Website, website_id)

    def update(self, website_id: int, data: WebsiteUpdate) -> Website | None:
        """
        Update a website's data.

        Parameters
        ----------
        website_id : int
            The id of the product that'll be updated.
        data : WebsiteUpdate
            Validated payload containing the fields to be updated.

        Returns
        -------
        Website | None
            The newly updated Website.

        Raises
        ------
        sqlalchemy.exc.SQLAlchemyError
            If the commit fails for any database-related reason.
        """

        website = self.get(website_id)
        if website is None:
            return None
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(website, field, value)
        self._session.commit()
        self._session.refresh(website)
        return website

    def delete(self, website_id: int) -> bool:
        """
        Delete a website.

        Parameters
        ----------
        website_id : int
            The id of the website that'll be deleted.

        Returns
        -------
        bool
            True in case a successful deletion and False if id does not exist or deletion fails.

        Raises
        ------
        sqlalchemy.exc.SQLAlchemyError
            If the commit fails for any database-related reason.
        """

        website = self.get(website_id)
        if website is None:
            return False
        self._session.delete(website)
        self._session.commit()
        return True