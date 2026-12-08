import os
import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
from dotenv import load_dotenv
import json

load_dotenv("../.env")   # citeste parola din .env

DEMO_USER_ID = 1

user_info = {
    "name": "Zagan Claudiu",
    "excluded_ingredients": ['garlic', 'onion', 'honey', 'milk', 'peanuts'],
    "max_calories_per_serving": 600,
    "min_protein_per_serving": 35,
    "goal": "Weight Loss"
}

conn = psycopg2.connect(
    host=os.getenv("DB_HOST"), port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"), user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
)
cur = conn.cursor()

cur.execute("SELECT user_id FROM app_users WHERE user_id = %s", (DEMO_USER_ID, ))
rand = cur.fetchone()
print(rand)
if not rand:
    cur.execute(
        "INSERT INTO app_users (user_id, name, excluded_ingredients, max_calories_per_serving, min_protein_per_serving,goal)"
        " VALUES (%s, %s, %s, %s, %s, %s)",
        (DEMO_USER_ID, user_info["name"], json.dumps(user_info["excluded_ingredients"]), user_info["max_calories_per_serving"],
         user_info["min_protein_per_serving"], user_info["goal"]))
else:
    cur.execute(
        "UPDATE app_users set name = %s, excluded_ingredients = %s, max_calories_per_serving = %s, min_protein_per_serving = %s, goal = %s WHERE user_id = %s",
        (user_info["name"], json.dumps(user_info["excluded_ingredients"]), user_info["max_calories_per_serving"],
         user_info["min_protein_per_serving"], user_info["goal"], rand[0]))

# INSEREAZA USER DEMO




conn.commit()
cur.close()
conn.close()