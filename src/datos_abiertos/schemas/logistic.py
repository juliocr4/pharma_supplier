from __future__ import annotations

from pydantic import BaseModel, ConfigDict
from datetime import datetime


class LogisticCreate(BaseModel):

    model_config = ConfigDict(str_strip_whitespace=True)

    anio_mes: str
    naturaleza: str
    cod_producto: str
    producto: str
    cantidad: str
    unid_medida: str
    fecha_salida_cargue: datetime
    hora_salida_cargue: str
    fecha_llegada_descargue: datetime
    hora_llegada_descargue: str
    codigo_cargue: str
    cargue: str
    codigo_descargue: str
    descargue: str
    horas_viaje: str
    horas_espera_cargue: str
    horas_cargue: str
    horas_espera_descargue: float
    horas_descargue: float
    valor_pactado: float
    valor_pagado: float
    cantidad_remesas_viaje: float
    empresa_transporte: float
    placa: str
    configuracion: str
    conductor: float