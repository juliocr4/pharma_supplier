from __future__ import annotations

from pydantic import BaseModel, ConfigDict
from datetime import date


class NSOVigenteCreate(BaseModel):

    model_config = ConfigDict(str_strip_whitespace=True)

    expediente: int
    producto: str | None
    registro_sanitario: str
    registro_norm: str
    grupo: str | None
    registro_reno: int | None
    pais: str | None
    fecha_expedicion: date
    fecha_vencimiento: date
    estado_registro: str
    titular: str | None
    modalidad: str
    nombre_grupo: str
    nombre_direccion: str
    nombre_rol: str | None
    tipo_rol: str
    nivel_riesgo: str | None
    usos: str | None
    vida_util: str | None
