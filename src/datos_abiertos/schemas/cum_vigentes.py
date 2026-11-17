from __future__ import annotations

from pydantic import BaseModel, ConfigDict
from datetime import datetime


class CumVigenteCreate(BaseModel):

    model_config = ConfigDict(str_strip_whitespace=True)
    
    registro: str
    grupo: str
    expediente: int
    expediente_cum: int
    consecutivo_cum: int
    producto: str
    titular: str
    fecha_expedicion: datetime
    fecha_vencimiento: datetime | None
    estado_registro: str
    cantidad_cum: float
    descripcion_comercial: str
    estado_cum: str
    fecha_activo: datetime
    fecha_inactivo: datetime | None
    muestra_medica: bool
    unidad: str
    atc: str
    descripcion_atc: str
    via_administracion: str
    concentracion: str
    principio_activo: str
    unidad_medida: str
    cantidad: float
    unidad_referencia: str
    forma_farmaceutica: str
    nombre_rol: str
    tipo_rol: str
    modalidad: str
    ium: str | None