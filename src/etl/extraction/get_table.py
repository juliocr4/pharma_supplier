from configuration import soda_auth

import logging
import sodapy
import pandas as pd
import requests
from tqdm import tqdm

def get_table_by_id(
        identifier: str,
        log : logging.Logger | None = None,
        batch_size: int = 100000,
        ) -> pd.DataFrame:

    '''endpoint = f"https://www.datos.gov.co/api/v3/views/{identifier}/query.json"

    headers = {
        "X-App-Token" : soda_auth.token,
        "Accept" : "application/json",
        "Authorization" : f"Basic {soda_auth.keyid}:{soda_auth.keysecret}",
    }

    payload = {
        "query": "SELECT *",
        "includeSystem": False
    }

    res = requests.get(url = endpoint, headers = headers, params = params, json = payload)
    # ':id', ':version', ':created_at', ':updated_at'
    print(pd.DataFrame(res.json()).columns)
    return res'''

    client = sodapy.Socrata(
        domain = "www.datos.gov.co",
        app_token = soda_auth.token,
        username = None,
        password = None
    )

    n_records = int(client.get(identifier, select="COUNT(*)")[0].get('COUNT'))

    if n_records >= batch_size:
        records = []
        for i in tqdm(range(1, n_records // batch_size + 1), total = n_records // batch_size):
            try:
                results = client.get(identifier, limit = batch_size, offset = int(i * batch_size))
                records.extend(results)
            except requests.exceptions.HTTPError as err:
                status_code = err.response.status_code
                if log:
                    log.exception(f"HTTP Error {status_code}: {err.response.text}")
    else:
        records = client.get(identifier)

    return pd.DataFrame(records)

