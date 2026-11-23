from __future__ import annotations

from sqlalchemy.orm import Session

from etl.db.models import NSOVigente
from etl.schemas import NSOVigenteCreate



class CumVigenteRepository:

    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, data: NSOVigenteCreate) -> NSOVigente:

        cum_vigente = NSOVigente(**data.model_dump(mode="json"))
        self._session.add(cum_vigente)
        self._session.commit()
        self._session.refresh(cum_vigente)
        return cum_vigente