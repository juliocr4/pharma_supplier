from datos_abiertos.db.models.base import Base

from sqlalchemy import Date, Text, Numeric, Integer, Boolean, String
from sqlalchemy.orm import Mapped, mapped_column
from datetime import date

class PrecioMaximo(Base):

    __tablename__ = "precios_maximos"
    __table_args__ = (
        {"schema": "datos_abiertos"}
    )

    id : Mapped[int] = mapped_column(primary_key=True)
    no : Mapped[float] = mapped_column(Numeric)
    id_mr : Mapped[str] = mapped_column(String(5))
    mercado_relevante : Mapped[str] = mapped_column(Text)
    cum : Mapped[str] = mapped_column(Text)
    medicamento : Mapped[str] = mapped_column(Text)
    cantidad_x_uni_medida : Mapped[float] = mapped_column(Numeric)
    uni_medida : Mapped[str] = mapped_column(Text)
    pmv_tp_ts_tf_inst : Mapped[float] = mapped_column(Numeric)
    margen_ips : Mapped[float] = mapped_column(Numeric)
    pmv_tp_ts_tf_com : Mapped[float] = mapped_column(Numeric)
    pmv_tf_com : Mapped[float] = mapped_column(Numeric)
    circular_cnpmdm : Mapped[str] = mapped_column(Text)
    fecha_ini_vigencia_pmv : Mapped[date] = mapped_column(Date)
    expediente : Mapped[int] = mapped_column(Integer)
    consecutivo : Mapped[int] = mapped_column(Integer)
    ium : Mapped[str] = mapped_column(Text)
