from fastapi import FastAPI
from app.db import get_connection
app = FastAPI()

@app.get('/api/health')
def health():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM recipes")
    recipes_number = cur.fetchone()[0]
    cur.close()
    conn.close()
    return {"recipes_number" : recipes_number}


