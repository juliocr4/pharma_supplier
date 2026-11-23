from datos_abiertos.db.models.base import Base

from sqlalchemy import Date, Text, Numeric, Integer, Boolean, String
from sqlalchemy.orm import Mapped, mapped_column
from datetime import date

# TODO: Agregar registro_norm y registro_reno
class MedVigente(Base):

    __tablename__ = "med_vigentes"
    __table_args__ = (
        {"schema": "datos_abiertos"}
    )

    id : Mapped[int] = mapped_column(primary_key=True)
    registro_sanitario: Mapped[str] = mapped_column(Text)
    registro_norm : Mapped[str] = mapped_column(Text)
    registro_reno : Mapped[int] = mapped_column(Integer)
    grupo :  Mapped[str] = mapped_column(String(6))
    expediente : Mapped[int] = mapped_column(Integer)
    expediente_cum : Mapped[int] = mapped_column(Integer)
    consecutivo_cum : Mapped[int] = mapped_column(Integer)
    producto :  Mapped[str] = mapped_column(Text)
    titular :  Mapped[str] = mapped_column(Text)
    fecha_expedicion : Mapped[date] = mapped_column(Date)
    fecha_vencimiento : Mapped[date] = mapped_column(Date)
    estado_registro :  Mapped[str] = mapped_column(Text)
    cantidad_cum : Mapped[float] = mapped_column(Numeric)
    descripcion_comercial : Mapped[str] = mapped_column(Text)
    estado_cum : Mapped[str] = mapped_column(Text)
    fecha_activo : Mapped[date] = mapped_column(Date)
    fecha_inactivo : Mapped[date] = mapped_column(Date)
    muestra_medica : Mapped[bool] = mapped_column(Boolean)
    unidad :  Mapped[str] = mapped_column(Text)
    atc :  Mapped[str] = mapped_column(Text)
    descripcion_atc :  Mapped[str] = mapped_column(Text)
    via_administracion :  Mapped[str] = mapped_column(Text)
    concentracion :  Mapped[str] = mapped_column(String(1))
    principio_activo :  Mapped[str] = mapped_column(Text)
    unidad_medida :  Mapped[str] = mapped_column(Text)
    cantidad : Mapped[float] = mapped_column(Numeric)
    unidad_referencia :  Mapped[str] = mapped_column(Text)
    forma_farmaceutica :  Mapped[str] = mapped_column(Text)
    nombre_rol :  Mapped[str] = mapped_column(Text)
    tipo_rol :  Mapped[str] = mapped_column(Text)
    modalidad :  Mapped[str] = mapped_column(Text)
    ium :  Mapped[str] = mapped_column(Text)

