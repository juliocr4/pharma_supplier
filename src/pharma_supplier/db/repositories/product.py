from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy import select

from pharma_supplier.db.models.product import Product
from pharma_supplier.schemas.product import ProductCreate, ProductUpdate


class ProductRepository:
    """
    Data access layer for :class:`Product` entities.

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

    def create(self, data: ProductCreate) -> None:
        """
        Create and persist a new product.

        Parameters
        ----------
        data : ProductCreate
            Validated payload containing the fields for the new product
            (product_id, price, etc.).

        Returns
        -------
        Product
            The newly created product, refreshed from the database so
            that server-generated values (e.g. ``product_id``) are
            populated.

        Raises
        ------
        sqlalchemy.exc.IntegrityError
            If the insert violates a database constraint.
        sqlalchemy.exc.SQLAlchemyError
            If the commit fails for any other database-related reason.
        """

        stmt = insert(Product).values(**data.model_dump(mode="json"))

        result = self._session.execute(stmt)
        self._session.commit()

    def get(self, product_id: int) -> Product | None:
        """
        Query a product by its product_id.

        Parameters
        ----------
        product_id : int
            The id of the product to be queried.

        Returns
        -------
        Product or None
            The product queried in case it exists and None otherwise.

        Raises
        ------
        sqlalchemy.exc.SQLAlchemyError
            If the commit fails for any database-related reason.
        """

        return self._session.get(Product, product_id)

    def list_by_supplier(self, supplier_name: str, limit: int = 100) -> list[Product] | None:
        """
        Query a list of products offered by a supplier.

        Parameters
        ----------
        supplier_name : str
            The name of the supplier .i.e the store.
        limit : int
            The number of products to be listed.

        Returns
        -------
        list[Product] | None
            List of at most N = limit products offered by the store in case it exists and None otherwise.

        Raises
        ------
        sqlalchemy.exc.SQLAlchemyError
            If the commit fails for any database-related reason.
        """

        stmt = select(Product).where(Product.supplier_name == supplier_name).limit(limit)
        return list(self._session.scalars(stmt))

    def update(self, product_id: int, data: ProductUpdate) -> Product | None:
        """
        Update a product's data.

        Parameters
        ----------
        product_id : int
            The id of the product that'll be updated.
        data : ProductUpdate
            Validated payload containing the fields to be updated.

        Returns
        -------
        Product | None
            The newly updated Product.

        Raises
        ------
        sqlalchemy.exc.SQLAlchemyError
            If the commit fails for any database-related reason.
        """

        product = self.get(product_id)
        if product is None:
            return None
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(product, field, value)
        self._session.commit()
        self._session.refresh(product)
        return product

    def delete(self, product_id: int) -> bool:
        """
        Delete a product.

        Parameters
        ----------
        product_id : int
            The id of the product that'll be deleted.

        Returns
        -------
        bool
            True in case a successful deletion and False if id does not exist or deletion fails.

        Raises
        ------
        sqlalchemy.exc.SQLAlchemyError
            If the commit fails for any database-related reason.
        """

        product = self.get(product_id)
        if product is None:
            return False
        self._session.delete(product)
        self._session.commit()
        return True

    def upsert(self, data: ProductCreate) -> Product:
        """
        Create a product and in case it exists updated it.

        Parameters
        ----------
        data : ProductCreate
            Validated payload containing the fields for the new product
            (product_id, price, etc.)..

        Returns
        -------
        Product
            The created or updated product.

        Raises
        ------
        sqlalchemy.exc.SQLAlchemyError
            If the commit fails for any database-related reason.
        """

        stmt = insert(Product).values(**data.model_dump(mode="json"))
        stmt = stmt.on_conflict_do_update(
            index_elements=["sku", "supplier_name"],
            set_={
                "name": stmt.excluded.name,
                "price": stmt.excluded.price,
                "url": stmt.excluded.url,
            },
        )
        self._session.execute(stmt)
        self._session.commit()
        return self.get(data.product_id)