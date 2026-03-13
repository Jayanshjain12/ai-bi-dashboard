import pandas as pd
from sqlalchemy import text
from .database import get_engine

def execute_sql(query: str) -> pd.DataFrame:
    """Executes a SQL query against the database and returns a Pandas DataFrame."""
    engine = get_engine()
    try:
        with engine.connect() as conn:
            df = pd.read_sql(text(query), conn)
            return df
    except Exception as e:
        print(f"Error executing query: {e}")
        raise e
