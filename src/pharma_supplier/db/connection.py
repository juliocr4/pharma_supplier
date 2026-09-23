from __future__ import annotations

import logging
from types import TracebackType

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker

from pharma_supplier.config import Settings, settings

logger = logging.getLogger(__name__)


class DatabaseConnection:
    """Manages the SQLAlchemy engine/session lifecycle for the app.

    Usage:
        with DatabaseConnection(settings) as db:
            db.ping()
            with db.session() as session:
                ...
    """

    def __init__(self, config: Settings = settings) -> None:
        self._config = config
        self._engine: Engine | None = None
        self._session_factory: sessionmaker[Session] | None = None

    @property
    def url(self) -> str:
        return (
            f"postgresql+psycopg://{self._config.db_user}:"
            f"{self._config.db_password}@{self._config.host}/"
            f"{self._config.db_name}"
        )

    def connect(self) -> None:
        if self._engine is not None:
            return
        self._engine = create_engine(self.url, pool_pre_ping=True)
        self._session_factory = sessionmaker(bind=self._engine, expire_on_commit=False)
        logger.info("Database engine created for host=%s db=%s", self._config.host, self._config.db_name)

    def disconnect(self) -> None:
        if self._engine is not None:
            self._engine.dispose()
            logger.info("Database engine disposed")
        self._engine = None
        self._session_factory = None

    def session(self) -> Session:
        if self._session_factory is None:
            raise RuntimeError("DatabaseConnection is not connected. Use it as a context manager or call connect().")
        return self._session_factory()

    def ping(self) -> bool:
        """Run a trivial query to verify the connection is alive."""
        if self._engine is None:
            raise RuntimeError("DatabaseConnection is not connected.")
        try:
            with self._engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return True
        except SQLAlchemyError:
            logger.exception("Database ping failed")
            return False

    def __enter__(self) -> "DatabaseConnection":
        self.connect()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.disconnect()