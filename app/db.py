import os
import psycopg2
from dotenv import load_dotenv
from pathlib import Path


load_dotenv(Path(__file__).resolve().parent.parent / ".env") # calculam calea pornind de la 'db.py'
def get_connection():
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST"), port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"), user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
    )
    return conn
