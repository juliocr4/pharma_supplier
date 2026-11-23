import pandas as pd
from pydantic import TypeAdapter, ValidationError
from sqlalchemy import insert
from tqdm import tqdm
import importlib
from typing import List
import logging

from connection import DatabaseConnection


def load_dataframe(
        df : pd.DataFrame,
        model_name : str,
        log : logging.Logger | None = None,
        chunk_size : int = 10000
        ):

    schema_name = model_name + 'Create'

    module_schemas = importlib.import_module('etl.schemas')
    module_models = importlib.import_module('etl.db.models')

    try:
        schema_class = getattr(module_schemas, schema_name)
        adapter = TypeAdapter(List[schema_class])
    except AttributeError:
        log.error(f'Cannot import "{schema_name}" from "etl.schemas"')
        exit()

    try:
        model_class = getattr(module_models, model_name)
    except AttributeError:
        log.error(f'Cannot import "{model_name}" from "etl.db.models"')
        exit()

    df = df.astype(object).where(df.notna(), None)

    with DatabaseConnection() as db:
        db.connect()
        session = db.session()

        for start in tqdm(range(0, len(df), chunk_size), total = len(df)//chunk_size + 1):
            chunk = df.iloc[start:start + chunk_size]
            records = chunk.to_dict(orient="records")

            try:
                validated = adapter.validate_python(records)
            except ValidationError as e:
                raise ValueError(f"Validation failed in rows {start}-{start+len(chunk)}") from e

            rows = [item.model_dump() for item in validated]
            session.execute(insert(model_class), rows)

        session.commit()