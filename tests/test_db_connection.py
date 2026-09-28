from unittest.mock import MagicMock, patch

import pytest
from sqlalchemy.exc import SQLAlchemyError

from pharma_supplier.config import DBSettings
from pharma_supplier.db.connection import DatabaseConnection


@pytest.fixture
def config() -> DBSettings:
    return DBSettings(db_host="localhost", db_name="test_db", db_user="test", db_password="secret")

def test_url_is_built_correctly(config: DBSettings) -> None:
    db = DatabaseConnection(config)
    assert db.url == "postgresql+psycopg://test:secret@localhost/test_db"

def test_session_before_connect_raises(config: DBSettings) -> None:
    db = DatabaseConnection(config)
    with pytest.raises(RuntimeError, match="not connected"):
        db.session()

def test_ping_before_connect_raises(config: DBSettings) -> None:
    db = DatabaseConnection(config)
    with pytest.raises(RuntimeError, match="not connected"):
        db.ping()

@patch("pharma_supplier.db.connection.create_engine")
def test_context_manager_connects_and_disconnects(mock_create_engine, config: DBSettings) -> None:
    mock_engine = MagicMock()
    mock_create_engine.return_value = mock_engine

    with DatabaseConnection(config) as db:
        assert db._engine is mock_engine
        mock_create_engine.assert_called_once()

    assert db._engine is None
    mock_engine.dispose.assert_called_once()

def test_connect_after_connect(config: DBSettings) -> None:
    with DatabaseConnection(config) as db:
        assert db.connect() is None

@patch("pharma_supplier.db.connection.create_engine")
def test_ping_returns_true_on_success(mock_create_engine, config: DBSettings) -> None:
    mock_engine = MagicMock()
    mock_create_engine.return_value = mock_engine

    with DatabaseConnection(config) as db:
        result = db.ping()

    assert result is True
    mock_engine.connect.assert_called_once()

@patch("pharma_supplier.db.connection.create_engine")
def test_ping_returns_false_on_failure(mock_create_engine, config: DBSettings) -> None:
    mock_engine = MagicMock()
    mock_engine.connect.side_effect = SQLAlchemyError("boom")
    mock_create_engine.return_value = mock_engine

    with DatabaseConnection(config) as db:
        result = db.ping()

    assert result is False

@patch("pharma_supplier.db.connection.create_engine")
def test_connect_is_idempotent_when_engine_already_set(mock_create_engine, config: DBSettings):
    """Covers the early-return branch: `if self._engine is not None: return`."""
    db = DatabaseConnection(config)
    sentinel_engine = MagicMock()
    db._engine = sentinel_engine

    db.connect()

    mock_create_engine.assert_not_called()
    assert db._engine is sentinel_engine

def test_session_returns_new_session_from_factory(config: DBSettings):
    """Covers `return self._session_factory()` in session()."""
    db = DatabaseConnection(config)
    mock_session = MagicMock()
    mock_factory = MagicMock(return_value=mock_session)
    db._session_factory = mock_factory

    result = db.session()

    mock_factory.assert_called_once_with()
    assert result is mock_session