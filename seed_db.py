import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

PGUSER = os.getenv("POSTGRES_USER","travel_user")
PGPASS = os.getenv("POSTGRES_PASSWORD","travel_pass")
PGDB   = os.getenv("POSTGRES_DB","travel_db")
PGHOST = os.getenv("POSTGRES_HOST","localhost")
PGPORT = os.getenv("POSTGRES_PORT","5433")

DATABASE_URL = f"postgresql+psycopg2://{PGUSER}:{PGPASS}@{PGHOST}:{PGPORT}/{PGDB}"
engine = create_engine(DATABASE_URL, future=True, echo=False)

def run_sql(path):
    with engine.begin() as conn:
        conn.execute(text(open(path, "r").read()))

if __name__ == "__main__":
    print("Creating tables...")
    run_sql("models.sql")
    print("Done!")
