import logging
import pandas as pd
import re

from etl.extraction import get_table_by_id


# TODO: Add column validation when a dataframe is passed directly
def trans_med_vigentes(
        log : logging.Logger | None = None,
        df : pd.DataFrame | None = None
        ) -> pd.DataFrame:

    id = "i7cb-raxc"
    if df is None:
        df = get_table_by_id(log = log, identifier = id)

    #df['expediente'] = df.expediente.astype(int)

    replace_re = re.compile(r"-|\s|\.")
    df_temp = df.registrosanitario.str.replace(replace_re, '', regex = True)

    invima_code_re = re.compile(r"(\d{4}([a-zA-Z]{1,4})\d+|(RSMEXP)\d{5,})(R(\d))?")
    df_temp = df_temp.str.extract(invima_code_re)

    df['registro_norm'] = df_temp[0]
    df['grupo'] = df_temp[1]
    df['grupo'][~df_temp[2].isna()] = "RSMEXP"
    df['registro_reno'] = df_temp[4]
    del df_temp

    df['fechaexpedicion'] = pd.to_datetime(df.fechaexpedicion, format="%m/%d/%Y")
    df['fechavencimiento'] = pd.to_datetime(df.fechavencimiento, errors='coerce', format="%m/%d/%Y")
    df['fechavencimiento'] = df['fechavencimiento'].fillna(pd.Timestamp.max.date())

    #df['expedientecum'] = df.expedientecum.astype(int)
    #df['consecutivocum'] = df.consecutivocum.astype(int)
    #df['cantidadcum'] = df.cantidadcum.astype(float)

    df['fechaactivo'] = pd.to_datetime(df.fechaactivo, format="%m/%d/%Y")
    df['fechainactivo'] = pd.to_datetime(df.fechainactivo, errors='coerce', format="%m/%d/%Y")
    df['fechainactivo'] = df['fechainactivo'].fillna(pd.Timestamp.max.date())

    df['muestramedica'] = df.muestramedica == 'Si'

    df = df.rename(
        columns={
        'registrosanitario' : 'registro_sanitario',
        'fechaexpedicion' : 'fecha_expedicion',
        'fechavencimiento' : 'fecha_vencimiento',
        'estadoregistro' : 'estado_registro',
        'expedientecum' : 'expediente_cum',
        'consecutivocum' : 'consecutivo_cum',
        'cantidadcum' : 'cantidad_cum',
        'descripcioncomercial' : 'descripcion_comercial',
        'estadocum' : 'estado_cum',
        'fechaactivo' : 'fecha_activo',
        'muestramedica' : 'muestra_medica',
        'descripcionatc' : 'descripcion_atc',
        'viaadministracion' : 'via_administracion',
        'principioactivo' : 'principio_activo',
        'unidadmedida' : 'unidad_medida',
        'unidadreferencia' : 'unidad_referencia',
        'formafarmaceutica' : 'forma_farmaceutica',
        'nombrerol' : 'nombre_rol',
        'tiporol' : 'tipo_rol',
        'fechainactivo' : 'fecha_inactivo',
        }
    )

    return df



