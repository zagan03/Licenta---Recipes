from fastapi import FastAPI
from psycopg.errors import ForeignKeyViolation

from app.db import get_connection
from psycopg2.extras import RealDictCursor
from fastapi import HTTPException
from pydantic import BaseModel, Field
import json
from psycopg2.errors import ForeignKeyViolation
from fastapi.staticfiles import StaticFiles
from pathlib import Path

app = FastAPI()
PAGE_LIMIT = 20
DEMO_USER_ID = 1
RECIPE_LIMIT_RECOMMENDATION = 10


class ProfileUpdate(BaseModel):
    name: str
    excluded_ingredients: list[str] = []
    max_calories_per_serving: int | None = Field(default=None, ge=0) # optional
    min_protein_per_serving: int | None = Field(default=None, ge=0) # optional
    goal: str | None = None # optional

class RatingUpdate(BaseModel):
    rating: int = Field(ge = 1, le = 5)





@app.get('/api/health')
def health():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM recipes")
    recipes_number = cur.fetchone()[0]
    cur.close()
    conn.close()
    return {"recipes_number" : recipes_number}

@app.get('/api/recipes')
def list_recipes(q: str = None, page: int = 1, max_calories: float = None, min_protein: float = None, exclude: str = None):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cols = ['recipe_id', 'name', 'n_ratings', 'images', 'total_minutes', 'recipe_category', 'calories',
            'protein_content', 'recipe_servings', 'weighted_score', 'avg_rating']

    conditions = []   # bucatile de SQL pentru WHERE, ex: "name ILIKE %s"
    params = []       # valorile pentru %s, in aceeasi ordine

    # Cautare dupa nume: fiecare cuvant trebuie sa apara in nume, in orice ordine
    if q:
        for word in q.split():
            conditions.append("name ILIKE %s")
            params.append(f"%{word}%")
    # Filtru de max_calories si min_protein
    if max_calories is not None:
        conditions.append(f"calories <= %s")
        params.append(max_calories)
    if min_protein is not None:
        conditions.append(f"protein_content >= %s")
        params.append(min_protein)

    # Filtru de ingrediente excluse
    if exclude is not None:
        for item in exclude.split(","):
            ingredient = item.strip()
            if ingredient:
                conditions.append("NOT EXISTS (SELECT 1 FROM jsonb_array_elements_text(recipe_ingredient_parts) AS ing WHERE ing ilike %s)")
                params.append(f"%{ingredient}%")

    # WHERE doar daca exista conditii
    where = ""
    if conditions:
        where = "WHERE " + " AND ".join(conditions)

    cur.execute(
        f"SELECT {', '.join(cols)} FROM recipes {where} "
        f"ORDER BY weighted_score DESC, recipe_id "
        f"LIMIT %s OFFSET %s",
        params + [PAGE_LIMIT, PAGE_LIMIT * (page - 1)]
    )

    recipes = cur.fetchall()
    cur.close()
    conn.close()
    return {"recipes": recipes}

@app.get("/api/recipes/{recipe_id}")
def get_recipe(recipe_id: int):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)


    detail_cols = ['recipe_id', 'name', 'description', 'images', 'recipe_category', 'keywords',
                   'recipe_ingredient_parts', 'recipe_instructions', 'total_minutes', 'recipe_servings',
                   'calories', 'fat_content', 'saturated_fat_content', 'cholesterol_content',
                   'sodium_content', 'carbohydrate_content', 'fiber_content', 'sugar_content',
                   'protein_content', 'n_ratings', 'avg_rating', 'date_published']

    cur.execute(
        f"SELECT {', '.join(detail_cols)} FROM recipes WHERE recipe_id = %s "
    , (recipe_id,))
    result = cur.fetchone()
    cur.close()
    conn.close()
    if result is None:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return {"recipe": result}

@app.get("/api/profile")
def show_profile():
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    cur.execute(
        "SELECT * FROM app_users WHERE user_id = %s" ,
        (DEMO_USER_ID, )
    )
    result = cur.fetchone()

    cur.close()
    conn.close()
    if result is None:
        raise HTTPException(status_code=404, detail="User not found")
    return {"profile": result}

@app.put("/api/profile")
def update_profile(data: ProfileUpdate):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute(f"UPDATE app_users set name = %s, excluded_ingredients = %s, max_calories_per_serving = %s, min_protein_per_serving = %s, goal = %s WHERE user_id = %s",
                (data.name, json.dumps(data.excluded_ingredients), data.max_calories_per_serving, data.min_protein_per_serving, data.goal, DEMO_USER_ID))
    updated_rows = cur.rowcount
    conn.commit()
    cur.close()
    conn.close()
    if updated_rows == 0:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "Profilul a fost updatat!"}

@app.put("/api/recipes/{recipe_id}/rating")
def update_rating(recipe_id: int, data: RatingUpdate):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    try:
        cur.execute("INSERT INTO app_ratings (user_id, recipe_id, rating) VALUES (%s, %s, %s) ON CONFLICT (user_id, recipe_id) DO UPDATE SET rating = EXCLUDED.rating",
                    (DEMO_USER_ID, recipe_id, data.rating))
        conn.commit()
    except ForeignKeyViolation:
        conn.rollback()
        raise HTTPException(status_code=404, detail="Recipe not found")
    finally:
        cur.close()
        conn.close()

    return {"message": "Rating-ul a fost trimis!"}

@app.get("/api/recommendations")
def recommendations():
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute(
        "SELECT * FROM app_users WHERE user_id = %s",
        (DEMO_USER_ID,)
    )
    profile = cur.fetchone()
    if profile is None:
        cur.close()
        conn.close()
        raise HTTPException(status_code=404, detail="User not found")

    conditions = []
    params = []
    if profile["max_calories_per_serving"] is not None:
        conditions.append("calories <= %s")
        params.append(profile["max_calories_per_serving"])
    if profile["min_protein_per_serving"] is not None:
        conditions.append("protein_content >= %s")
        params.append(profile["min_protein_per_serving"])
    if profile["excluded_ingredients"] is not None:
        for ingredient in profile["excluded_ingredients"]:
            conditions.append(
                "NOT EXISTS (SELECT 1 FROM jsonb_array_elements_text(recipe_ingredient_parts) AS ing WHERE ing ILIKE %s)")
            params.append(f"%{ingredient}%")
    # eliminam retetele care au fost deja reviewed
    conditions.append(
        "NOT EXISTS (SELECT 1 FROM app_ratings ar WHERE ar.user_id = %s AND ar.recipe_id = r.recipe_id ) "
    )
    params.append(DEMO_USER_ID)

    where = "WHERE " + " AND ".join(conditions)
    cols = ['recipe_id', 'name', 'n_ratings', 'images', 'total_minutes', 'recipe_category', 'calories',
            'protein_content', 'recipe_servings', 'weighted_score', 'avg_rating']
    cur.execute(
        f"SELECT {', '.join(cols)} FROM recipes r {where} "
        f"ORDER BY r.weighted_score DESC, r.recipe_id "
        f"LIMIT %s",
        params + [RECIPE_LIMIT_RECOMMENDATION]
    )

    top_recipes = cur.fetchall()
    cur.close()
    conn.close()
    return {"recipes": top_recipes}


app.mount("/", StaticFiles(directory=Path(__file__).resolve().parent / "static", html=True), name="static")
"""
mount("/", ...) = „orice adresa care nu e un endpoint /api/... cauta un fisier in folder”;
html=True = la adresa "/" serveste automat index.html.
Pus la final, prinde doar ce nu s-a potrivit cu niciun endpoint.
"""