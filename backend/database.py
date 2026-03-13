import pandas as pd
from sqlalchemy import create_engine
import os

DB_PATH = "sales.db"
CSV_PATH = "dataset/sales.csv"

def init_db(csv_path=CSV_PATH, db_path=DB_PATH):
    """Loads the CSV into the SQLite database."""
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"{csv_path} not found. Please upload a dataset or run the generation script.")
        
    df = pd.read_csv(csv_path)
    engine = create_engine(f"sqlite:///{db_path}")
    
    # Replace existing table for simplicity
    df.to_sql("sales", engine, index=False, if_exists="replace")
    print(f"Database initialized with {len(df)} rows from {csv_path}.")

def get_engine(db_path=DB_PATH):
    return create_engine(f"sqlite:///{db_path}")

if __name__ == "__main__":
    init_db()
