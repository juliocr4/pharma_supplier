import pandas as pd
from sqlalchemy import insert

from connection.connection import DatabaseConnection
from datos_abiertos.db.models import PrecioMaximo

csv_file = "datos/cleaned_prices_2.csv"

def main():
    data = pd.read_csv(csv_file,
                       dtype={
                           'no': float,
                           'id_mr' : str,
                           'mercado_relevante' : str,
                           'cum' : str,
                           'medicamento' : str,
                           'cantidad_x_uni_medida' : float,
                           'uni_medida' : str,
                           'pmv_tp_ts_tf_inst' : float,
                           'margen_ips' : float,
                           'pmv_tp_ts_tf_com' : float,
                           'pmv_tf_com' : float,
                           'circular_cnpmdm' : str,
                           'fecha_ini_vigencia_pmv' : object,
                           'expediente' : "Int64",
                           'consecutivo' : "Int64",
                           'ium' : str
                       },
                       index_col=0,
                       )

    data['fecha_ini_vigencia_pmv'] = pd.to_datetime(data['fecha_ini_vigencia_pmv'], format='%Y-%m-%d')
    data = data.to_dict('records')

    with DatabaseConnection() as db:
        db.connect()
        session = db.session()

        session.execute(insert(PrecioMaximo), data)
        session.commit()
        session.close()


if __name__ == "__main__":
    main()