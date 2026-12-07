import os
import psycopg

DSN = os.getenv("DATABASE_URL", "postgresql://postgres:pass@localhost:5432/snip")

def get_conn():
    return psycopg.connect(DSN)
