from configuration import APIKeysSettings, ExaSettings
from connection.connection import DatabaseConnection
from web_scraping.db.repositories import WebsiteRepository
from web_scraping.schemas.website import WebsiteCreate
from sqlalchemy.exc import IntegrityError
from pydantic import ValidationError
import time
from exa_py import Exa
import logging


CONFIG_FILE = "exa_config.yaml"


def run_exa_agent(
        log : logging.Logger) -> dict:
    """
    Run the Exa agent and return its structured output. Raises on any failure.

    Returns
    -------
    dict
        The structured data found by the agent
    """

    api_keys = APIKeysSettings()
    exa_settings = ExaSettings.from_yaml(CONFIG_FILE)
    log.info("Config loaded from %s", CONFIG_FILE)
    log.debug("Exa query: %s", exa_settings.query)

    exa = Exa(api_key=api_keys.exa_key)

    started = time.perf_counter()
    run = exa.agent.runs.create(
        query=exa_settings.query,
        output_schema=exa_settings.output_schema.model_dump(mode="json"),
    )
    log.info("Agent run created (id=%s), waiting for completion...", run.id)

    completed_run = exa.agent.runs.poll_until_finished(run.id)
    elapsed = time.perf_counter() - started

    log.info(
        "Run %s finished in %.1fs (status=%s)",
        run.id, elapsed, getattr(completed_run, "status", "unknown"),
    )

    output = completed_run.output.structured if completed_run.output else None
    if not output:
        raise RuntimeError(f"Run {run.id} finished without structured output")
    return output

def save_stores(
        stores: list[dict],
        log: logging.Logger | None) -> tuple[int, int, int]:
    """
    Insert stores one by one; a bad store never stops the others.

    Parameters
    ----------
    stores : list[dict]
        A list of stores to be saved in the database, each one need to have the same structure as the output of run_exa_agent

    Returns
    -------
    (created, duplicated, failed): Tuple(int, int, int)
        The number of registers from the input 'stores' that was successfully stored,
        already present in the database and the ones which failed respectively
    """
    created = duplicates = failed = 0
    log = log if log else logging.getLogger(__name__)

    with DatabaseConnection() as db:
        db.connect()
        session = db.session()
        repository = WebsiteRepository(session=session)

        for index, store in enumerate(stores, start=1):
            root_url = store.get("root_url")
            store_name = store.get("store_name", "")
            label = f"[{index}/{len(stores)}] {root_url}"

            if not root_url:
                failed += 1
                log.warning("%s skipped: missing root_url (data=%s)", label, store)
                continue

            try:
                website = WebsiteCreate(root_url=root_url, store_name=store_name)
                repository.create(data=website)
                created += 1
                log.info("%s stored (name=%r)", label, store_name)
            except ValidationError as exc:
                failed += 1
                log.warning("%s invalid data: %s", label, exc.errors(include_url=False))
            except IntegrityError:
                session.rollback()
                duplicates += 1
                log.info("%s already in DB, skipped", label)
            except Exception:
                session.rollback()
                failed += 1
                log.exception("%s unexpected error while storing", label)

    return created, duplicates, failed