import pandas as pd
from sqlalchemy import insert

from connection.connection import DatabaseConnection
from datos_abiertos.db.models import CumVigente

csv_file = "datos/cleaned_cum_5.csv"

def main():
    data = pd.read_csv(csv_file,
                       dtype={
                           'register': str,
                           'group': str,
                           'expediente': int,
                           'expediente_cum': int,
                           'consecutivo_cum': int,
                           'producto': str,
                           'titular': str,
                           'fecha_expedicion': object,
                           'fecha_vencimiento': object,
                           'estado_registro': str,
                           'cantidad_cum': float,
                           'descripcion_comercial': str,
                           'estado_cum': str,
                           'fecha_activo': object,
                           'fecha_inactivo': object,
                           'muestra_medica': bool,
                           'unidad': str,
                           'atc': str,
                           'descripcion_atc': str,
                           'via_administracion': str,
                           'concentracion': str,
                           'principio_activo': str,
                           'unidad_medida': str,
                           'cantidad': float,
                           'unidad_referencia': str,
                           'forma_farmaceutica': str,
                           'nombre_rol': str,
                           'tipo_rol': str,
                           'modalidad': str,
                           'ium': str
                       },
                       index_col=0
                       )

    data['fecha_activo'] = pd.to_datetime(data['fecha_activo'], format='%Y-%m-%d', errors='coerce')
    data['fecha_inactivo'] = pd.to_datetime(data['fecha_inactivo'], format='%m/%d/%Y', errors='coerce')
    data['fecha_expedicion'] = pd.to_datetime(data['fecha_expedicion'], format='%Y-%m-%d', errors='coerce')
    data['fecha_vencimiento'] = pd.to_datetime(data['fecha_vencimiento'], format='%m/%d/%Y', errors='coerce')
    data = data.replace({pd.NaT: None}, inplace=False)

    data = data.to_dict('records')

    with DatabaseConnection() as db:
        db.connect()
        session = db.session()

        session.execute(insert(CumVigente), data)
        session.commit()
        session.close()


if __name__ == "__main__":
    main()