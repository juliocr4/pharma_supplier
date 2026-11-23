import logging
import pandas as pd
import re
import numpy as np

from etl.extraction import get_table_by_id


# TODO: Add column validation when a dataframe is passed directly
def trans_nso_vigentes(
        log : logging.Logger | None = None,
        df : pd.DataFrame | None = None
        ) -> pd.DataFrame:

    id = "ui32-p9f2"
    if df is None:
        df = get_table_by_id(log = log, identifier = id, batch_size = 20000)

    df = df.dropna(subset = ['rsynso'])

    df = df.rename(
        columns={
            'fechaexpedicion' : 'fecha_expedicion',
            'fechavencimiento' : 'fecha_vencimiento',
            'estadoregistro' : 'estado_registro',
            'nombredireccion' : 'nombre_direccion',
            'nombrerol' : 'nombre_rol',
            'nivelriesgo' : 'nivel_riesgo',
            'vidautil' : 'vida_util',
            'rol' : 'tipo_rol',
            'grupo' : 'nombre_grupo',
            'rsynso' : 'registro_sanitario'
        }
    )

    replace_re = re.compile(r"-|\s|\.")
    df_rsynso = df.registro_sanitario.str.replace(replace_re, '', regex=True)

    replace_re = re.compile(r"invima", re.IGNORECASE)
    df_rsynso = df_rsynso.str.replace(replace_re, '', regex=True)


    invima_code_re1 = re.compile(r"(^\d{4}([a-zA-Z]{1,4})\d+)(R(\d))?")
    df_temp_1 = df_rsynso.str.extract(invima_code_re1)
    df_temp_1 = df_temp_1.rename(columns={0: 'registro_norm', 1: 'grupo', 3: 'registro_reno'})[['registro_norm', 'registro_reno', 'grupo']]

    invima_code_re2 = re.compile(r"((^[a-zA-Z]{2,4})\d+([a-zA-Z]{2})?)")
    df_temp_2 = df_rsynso.str.extract(invima_code_re2)
    df_temp_2 = df_temp_2.rename(columns={0: 'registro_norm', 1: 'grupo', 2: 'pais'})[
        ['registro_norm', 'grupo', 'pais']]

    df_temp = df_temp_1.join(df_temp_2, lsuffix='_l', rsuffix='_r')
    df_temp = df_temp.fillna({
        "registro_norm_l": '',
        "registro_norm_r": '',
        "grupo_l": '',
        "grupo_r": ''
    })

    df['pais'] = df_temp.pais
    df['grupo'] = df_temp.grupo_l + df_temp.grupo_r
    df['registro_norm'] = df_temp.registro_norm_l + df_temp.registro_norm_r
    df['registro_reno'] = df_temp.registro_reno
    df = df.replace({"grupo": '', "registro_norm": ''}, np.nan)

    df = df.dropna(subset = ['registro_norm'])

    return df
