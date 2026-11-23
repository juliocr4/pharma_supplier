from datos_abiertos.db.models.base import Base

from sqlalchemy import Date, Text, Integer, String
from sqlalchemy.orm import Mapped, mapped_column
from datetime import date

# TODO: Agregar registro_norm y registro_reno
class NSOVigente(Base):

    __tablename__ = "nso_vigentes"
    __table_args__ = (
        {"schema": "datos_abiertos"}
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    expediente: Mapped[int] = mapped_column(Integer)
    producto: Mapped[str] = mapped_column(Text)
    registro_sanitario: Mapped[str] = mapped_column(Text)
    registro_norm: Mapped[str] = mapped_column(Text)
    grupo :  Mapped[str] = mapped_column(String(6))
    registro_reno: Mapped[int] = mapped_column(Integer)
    pais: Mapped[str] = mapped_column(Text)
    fecha_expedicion: Mapped[date] = mapped_column(Date)
    fecha_vencimiento: Mapped[date] = mapped_column(Date)
    estado_registro: Mapped[str] = mapped_column(Text)
    titular: Mapped[str] = mapped_column(Text)
    modalidad: Mapped[str] = mapped_column(Text)
    nombre_grupo: Mapped[str] = mapped_column(Text)
    nombre_direccion: Mapped[str] = mapped_column(Text)
    nombre_rol: Mapped[str] = mapped_column(Text)
    tipo_rol: Mapped[str] = mapped_column(Text)
    nivel_riesgo: Mapped[str] = mapped_column(Text)
    usos: Mapped[str] = mapped_column(Text)
    vida_util: Mapped[str] = mapped_column(Text)

