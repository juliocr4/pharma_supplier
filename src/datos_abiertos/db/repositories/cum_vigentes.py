from __future__ import annotations

from sqlalchemy.orm import Session

from datos_abiertos.db.models import CumVigente
from datos_abiertos.schemas import CumVigenteCreate



class CumVigenteRepository:

    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, data: CumVigenteCreate) -> CumVigente:

        cum_vigente = CumVigente(**data.model_dump(mode="json"))
        self._session.add(cum_vigente)
        self._session.commit()
        self._session.refresh(cum_vigente)
        return cum_vigente