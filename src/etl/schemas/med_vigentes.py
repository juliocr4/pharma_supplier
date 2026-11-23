from __future__ import annotations

from pydantic import BaseModel, ConfigDict
from datetime import datetime


class MedVigenteCreate(BaseModel):

    model_config = ConfigDict(str_strip_whitespace=True)
    
    registro_sanitario: str
    registro_norm : str
    registro_reno : int | None
    grupo: str
    expediente: int
    expediente_cum: int
    consecutivo_cum: int
    producto: str
    titular: str
    fecha_expedicion: datetime | None
    fecha_vencimiento: datetime
    estado_registro: str
    cantidad_cum: float
    descripcion_comercial: str | None
    estado_cum: str
    fecha_activo: datetime
    fecha_inactivo: datetime
    muestra_medica: bool
    unidad: str
    atc: str
    descripcion_atc: str
    via_administracion: str
    concentracion: str
    principio_activo: str
    unidad_medida: str
    cantidad: float
    unidad_referencia: str | None
    forma_farmaceutica: str
    nombre_rol: str
    tipo_rol: str
    modalidad: str
    ium: str | None