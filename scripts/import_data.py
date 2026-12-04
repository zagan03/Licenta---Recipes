# Script pentru a importa csv-urile din /data -> PostgreSQL

import os
import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
from dotenv import load_dotenv

load_dotenv("../.env")   # citeste parola din .env

conn = psycopg2.connect(
    host=os.getenv("DB_HOST"), port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"), user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
)
cur = conn.cursor()

# Golim tabelele, ca scriptul sa poata fi rulat de mai multe ori
cur.execute("TRUNCATE recipes, reviews CASCADE")

def to_rows(df):
    #NaN -> None (NULL in Postgres) si tipuri numpy -> tipuri Python.
    return df.astype(object).where(df.notna(), None).values.tolist()


# RECIPES

recipes = pd.read_csv("../data/recipes_subset_parsed.csv")

recipe_cols = {
    "RecipeId": "recipe_id",
    "Name": "name",
    "DatePublished": "date_published",
    "Description": "description",
    "Images": "images",
    "RecipeCategory": "recipe_category",
    "Keywords": "keywords",
    "RecipeIngredientParts": "recipe_ingredient_parts",
    "Calories": "calories",
    "FatContent": "fat_content",
    "SaturatedFatContent": "saturated_fat_content",
    "CholesterolContent": "cholesterol_content",
    "SodiumContent": "sodium_content",
    "CarbohydrateContent": "carbohydrate_content",
    "FiberContent": "fiber_content",
    "SugarContent": "sugar_content",
    "ProteinContent": "protein_content",
    "RecipeServings": "recipe_servings",
    "RecipeInstructions": "recipe_instructions",
    "n_ratings": "n_ratings",
    "TotalMinutes": "total_minutes",
}

recipes = recipes.rename(columns=recipe_cols)[list(recipe_cols.values())]

cols = ", ".join(recipe_cols.values())
execute_values(cur, f"INSERT INTO recipes ({cols}) VALUES %s", to_rows(recipes))
print("Retete inserate:", len(recipes))


# REVIEWS
reviews = pd.read_csv("../data/reviews_subset.csv")
review_cols = {
    "ReviewId": "review_id",
    "RecipeId": "recipe_id",
    "AuthorId": "author_id",
    "Rating": "rating",
    "DateSubmitted": "date_submitted",
}
reviews = reviews.rename(columns=review_cols)[list(review_cols.values())]

cols = ", ".join(review_cols.values())
execute_values(cur, f"INSERT INTO reviews ({cols}) VALUES %s", to_rows(reviews), page_size = 1000)
print("Recenzii inserate:", len(reviews))

conn.commit()
cur.close()
conn.close()
print("Datele au fost mutate in baza de date Postgre!")