import sys
import time

from exa_py import Exa
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError

from pharma_supplier.config import APIKeysSettings, ExaSettings
from pharma_supplier.db.connection import DatabaseConnection
from pharma_supplier.db.repositories import WebsiteRepository
from pharma_supplier.logger_config import get_logger
from pharma_supplier.schemas.website import WebsiteCreate

log = get_logger("get_websites")

CONFIG_FILE = "exa_config.yaml"


def run_exa_agent() -> dict:
    """Run the Exa agent and return its structured output. Raises on any failure."""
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


def save_stores(stores: list[dict]) -> tuple[int, int, int]:
    """Insert stores one by one; a bad store never stops the others.

    Returns (created, duplicates, failed).
    """
    created = duplicates = failed = 0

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


def main() -> int:
    log.info("Starting get_sites")

    try:
        output = run_exa_agent()
    except ValidationError as exc:
        log.error("Invalid settings: %s", exc.errors(include_url=False))
        return 1
    except FileNotFoundError as exc:
        log.error("Config file not found: %s", exc)
        return 1
    except Exception:
        log.exception("Exa agent run failed")
        return 1

    stores = output.get("stores") or []
    if not stores:
        log.warning("Agent returned no stores (output keys: %s)", list(output))
        return 0
    log.info("Agent returned %d stores", len(stores))

    try:
        created, duplicates, failed = save_stores(stores)
    except Exception:
        log.exception("Database error, nothing more could be saved")
        return 1

    log.info("Done. created=%d duplicates=%d failed=%d", created, duplicates, failed)
    return 1 if failed else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        log.warning("Interrupted by user")
        sys.exit(130)