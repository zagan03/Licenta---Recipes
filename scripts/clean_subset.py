import html
import pandas as pd

MIN_RATINGS = 10
MAX_CALORIES = 2000
MAX_SERVINGS = 100

nutrition = ["Calories", "FatContent", "SaturatedFatContent", "CholesterolContent",
             "SodiumContent", "CarbohydrateContent", "FiberContent",
             "SugarContent", "ProteinContent"]

cols = ["RecipeId", "Name", "Description", "RecipeCategory", "Keywords", "TotalTime",
        "DatePublished", "RecipeIngredientParts", "RecipeIngredientQuantities",
        "RecipeServings", "RecipeInstructions", "Images"] + nutrition


recipes = pd.read_csv("../data/recipes.csv", usecols=cols)
reviews = pd.read_csv("../data/reviews.csv",
                      usecols=["ReviewId", "RecipeId", "AuthorId", "Rating", "DateSubmitted"])

print("Retete la inceput:", len(recipes))

# Pasul 1 : Date Complete

recipes = recipes [
    recipes[nutrition].notna().all(axis=1)
    & (recipes["Calories"] > 0)
    & (recipes['RecipeServings'].notna())
].copy()
print("După pasul 1 (nutriție si portii complete):", len(recipes))

# Pasul 2 : destule rating-uri reale

rated = reviews[reviews['Rating'] > 0]
counts = rated.groupby('RecipeId').size()
recipes['n_ratings'] = recipes["RecipeId"].map(counts).fillna(0)

recipes = recipes[recipes['n_ratings'] >= MIN_RATINGS].copy()
print(f"Dupa pasul 2 (minimum {MIN_RATINGS} ratinguri):", len(recipes))

# Pasul 3 : valori absurde

recipes = recipes[recipes["Calories"] <= MAX_CALORIES].copy()
print(f"După pasul 3 (calorii <= {MAX_CALORIES}):", len(recipes))

recipes = recipes[recipes["RecipeServings"] <= MAX_SERVINGS].copy()
print(f"După pasul 4 (porții <= {MAX_SERVINGS}):", len(recipes))

# Am scos retetele care nu aveau ingrediente (avem character(0) din R adica sunt valori de lista goale)
recipes = recipes[recipes["RecipeIngredientParts"] != 'character(0)'].copy()

# Curatenie la nume: &amp; devine &
recipes["Name"] = recipes["Name"].fillna("").apply(html.unescape) # scoate caracterele de tipul &amp in & si &quot in ghilimele

# Recenziile care apartin retetelor ramase
reviews_subset = rated[rated['RecipeId'].isin(recipes["RecipeId"])]
print("Recenzii (cu rating real) pentru subset:", len(reviews_subset))

# Salvam
recipes.to_csv("../data/recipes_subset.csv", index=False)
reviews_subset.to_csv("../data/reviews_subset.csv", index=False)
print("Fisierele au fost salvate in data/")