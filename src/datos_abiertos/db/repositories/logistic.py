from __future__ import annotations

from sqlalchemy.orm import Session

from datos_abiertos.db.models.logistic import Logistic
from datos_abiertos.schemas.logistic import LogisticCreate



class LogisticRepository:

    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, data: LogisticCreate) -> Logistic:

        log = Logistic(**data.model_dump(mode="json"))
        self._session.add(log)
        self._session.commit()
        self._session.refresh(log)
        return log