import sys
from pydantic import ValidationError

from pharma_supplier.logger_config import get_logger
from pharma_supplier.scrapping.utils import  run_exa_agent, save_stores


log = get_logger("get_websites")

def main() -> int:
    log.info("Starting get_sites")

    try:
        output = run_exa_agent(log = log)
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