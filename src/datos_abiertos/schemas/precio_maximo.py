from __future__ import annotations

from pydantic import BaseModel, ConfigDict
from datetime import date


class PrecioMaximoCreate(BaseModel):

    model_config = ConfigDict(str_strip_whitespace=True)

    no: float
    id_mr : str
    mercado_relevante: str
    cum: str
    medicamento: str
    cantidad_x_uni_medida: float
    uni_medida : str
    pmv_tp_ts_tf_inst: float
    margen_ips: float
    pmv_tp_ts_tf_com: float
    pmv_tf_com: float
    circular_cnpmdm: str
    fecha_ini_vigencia_pmv : date
    expediente: int
    consecutivo: int
    ium: str