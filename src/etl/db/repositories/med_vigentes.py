from __future__ import annotations

from sqlalchemy.orm import Session

from etl.db.models import MedVigente
from etl.schemas import MedVigenteCreate



class CumVigenteRepository:

    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, data: MedVigenteCreate) -> MedVigente:

        cum_vigente = MedVigente(**data.model_dump(mode="json"))
        self._session.add(cum_vigente)
        self._session.commit()
        self._session.refresh(cum_vigente)
        return cum_vigente