import pytest
from testcontainers.community.postgres import PostgresContainer

from configuration import DBSettings
from connection.connection import DatabaseConnection


@pytest.mark.integration
def test_ping_against_real_postgres() -> None:
    with PostgresContainer("postgres:16") as pg:
        config = DBSettings(
            host=pg.get_container_host_ip() + f":{pg.get_exposed_port(5432)}",
            name=pg.dbname,
            user=pg.username,
            password=pg.password,
        )
        with DatabaseConnection(config) as db:
            assert db.ping() is True