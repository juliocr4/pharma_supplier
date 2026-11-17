from datos_abiertos.db.models.base import Base

from sqlalchemy import DateTime, Text, Numeric
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime

class Logistic(Base):

    __tablename__ = "logistics"
    __table_args__ = (
        {"schema": "datos_abiertos"}
    )

    anio_mes : Mapped[str] = mapped_column(Text)
    naturaleza : Mapped[str] = mapped_column(Text)
    cod_producto : Mapped[str] = mapped_column(Text)
    producto : Mapped[str] = mapped_column(Text)
    cantidad : Mapped[str] = mapped_column(Text)
    unid_medida : Mapped[str] = mapped_column(Text)
    fecha_salida_cargue : Mapped[datetime] = mapped_column(DateTime(timezone=True))
    hora_salida_cargue : Mapped[str] = mapped_column(Text)
    fecha_llegada_descargue : Mapped[datetime] = mapped_column(DateTime(timezone=True))
    hora_llegada_descargue : Mapped[str] = mapped_column(Text)
    codigo_cargue : Mapped[str] = mapped_column(Text)
    cargue : Mapped[str] = mapped_column(Text)
    codigo_descargue : Mapped[str] = mapped_column(Text)
    descargue : Mapped[str] = mapped_column(Text)
    horas_viaje : Mapped[str] = mapped_column(Text)
    horas_espera_cargue : Mapped[str] = mapped_column(Text)
    horas_cargue : Mapped[str] = mapped_column(Text)
    horas_espera_descargue : Mapped[float] = mapped_column(Numeric)
    horas_descargue : Mapped[float] = mapped_column(Numeric)
    valor_pactado : Mapped[float] = mapped_column(Numeric)
    valor_pagado : Mapped[float] = mapped_column(Numeric)
    cantidad_remesas_viaje : Mapped[float] = mapped_column(Numeric)
    empresa_transporte : Mapped[float] = mapped_column(Numeric)
    placa : Mapped[str] = mapped_column(Text)
    configuracion : Mapped[str] = mapped_column(Text)
    conductor : Mapped[float] = mapped_column(Numeric)
