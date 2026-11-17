from fastapi import FastAPI

from src.app.api.routes import local
from src.datos_abiertos.db.models import CumVigente
from src.datos_abiertos.db.models.base import Base
from src.connection.connection import DatabaseConnection



with DatabaseConnection() as db:
    db.connect()
    Base.metadata.create_all(bind=db._engine)  # en producción usa Alembic

app = FastAPI(title="Mi API", version="0.1.0")
app.include_router(local.router)


@app.get("/health", tags=["Sistema"])
def health():
    return {"status": "ok"}