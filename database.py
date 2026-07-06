import psycopg

from config import DATABASE_URL


def get_database_connection():
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL environment variable is missing")

    return psycopg.connect(DATABASE_URL)