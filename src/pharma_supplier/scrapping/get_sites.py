from exa_py import Exa
from pharma_supplier.config import APIKeysSettings, ExaSettings
from pharma_supplier.schemas.website import WebsiteCreate
from pharma_supplier.db.connection import DatabaseConnection
from pharma_supplier.db.repositories import WebsiteRepository

from pharma_supplier.logger_config import get_logger

log = get_logger("get_sites")


def main():
    api_keys = APIKeysSettings()
    exa_settings = ExaSettings.from_yaml("exa_config.yaml")

    exa = Exa(api_key = api_keys.exa_key)

    run = exa.agent.runs.create(
        query = exa_settings.query,
        output_schema = exa_settings.output_schema.model_dump(mode = "json")
    )

    completed_run = exa.agent.runs.poll_until_finished(run.id)
    output = completed_run.output.structured if completed_run.output else None

    for store in output.get('stores'):
        website = WebsiteCreate(root_url=store.get('url_root'), store_name=store.get('store_name', ''))
        with DatabaseConnection() as db:
            db.connect()
            WebsiteRepository(session = db.session()).create(data = website)


if __name__ == "__main__":
    main()