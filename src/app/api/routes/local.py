from fastapi import APIRouter, Query

from datos_abiertos.schemas import CumVigenteCreate
from src.app.services import search_items

router = APIRouter(prefix="/local", tags=["Base de datos local"])


@router.get("/items/search", response_model=list[CumVigenteCreate])
def get_items(
    q: str = Query(..., min_length=2),
    limit: int = Query(10, ge=1, le=50),
):
    return search_items(q, limit)