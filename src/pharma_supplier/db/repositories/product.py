from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy import select

from pharma_supplier.db.models.product import Product
from pharma_supplier.schemas.product import ProductCreate, ProductUpdate


class ProductRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, data: ProductCreate) -> Product:
        product = Product(**data.model_dump(mode="json"))
        self._session.add(product)
        self._session.commit()
        self._session.refresh(product)
        return product

    def get(self, product_id: int) -> Product | None:
        return self._session.get(Product, product_id)

    def get_by_sku(self, sku: str, supplier_name: str) -> Product | None:
        stmt = select(Product).where(Product.sku == sku, Product.supplier_name == supplier_name)
        return self._session.scalar(stmt)

    def list_by_supplier(self, supplier_name: str, limit: int = 100) -> list[Product]:
        stmt = select(Product).where(Product.supplier_name == supplier_name).limit(limit)
        return list(self._session.scalars(stmt))

    def update(self, product_id: int, data: ProductUpdate) -> Product | None:
        product = self.get(product_id)
        if product is None:
            return None
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(product, field, value)
        self._session.commit()
        self._session.refresh(product)
        return product

    def delete(self, product_id: int) -> bool:
        product = self.get(product_id)
        if product is None:
            return False
        self._session.delete(product)
        self._session.commit()
        return True

    def upsert(self, data: ProductCreate) -> Product:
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
        return self.get_by_sku(data.sku, data.supplier_name)