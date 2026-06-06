import psycopg2
from app.config.settings import DB_PARAMS

def get_conn():
    return psycopg2.connect(**DB_PARAMS)


    