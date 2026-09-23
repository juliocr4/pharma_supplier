import pytest
from testcontainers.community.postgres import PostgresContainer

from pharma_supplier.config import Settings
from pharma_supplier.db.connection import DatabaseConnection


@pytest.mark.integration
def test_ping_against_real_postgres() -> None:
    with PostgresContainer("postgres:16") as pg:
        config = Settings(
            host=pg.get_container_host_ip() + f":{pg.get_exposed_port(5432)}",
            db_name=pg.dbname,
            db_user=pg.username,
            db_password=pg.password,
        )
        with DatabaseConnection(config) as db:
            assert db.ping() is True