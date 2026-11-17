from __future__ import annotations

from sqlalchemy.orm import Session

from datos_abiertos.db.models import PrecioMaximo
from datos_abiertos.schemas import PrecioMaximoCreate



class CumVigenteRepository:

    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, data: PrecioMaximoCreate) -> PrecioMaximo:

        precio_maximo = PrecioMaximo(**data.model_dump(mode="json"))
        self._session.add(precio_maximo)
        self._session.commit()
        self._session.refresh(precio_maximo)
        return precio_maximo