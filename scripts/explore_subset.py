import pandas as pd


pd.set_option('display.max_columns', None)
pd.set_option("display.width", 200)
pd.set_option("display.max_colwidth", 80)
pd.set_option("display.max_colwidth", None)

cols = ['RecipeId', 'Name', 'Calories', 'FatContent', "SaturatedFatContent",  "CholesterolContent",
        'SodiumContent', 'CarbohydrateContent', 'FiberContent', 'SugarContent', 'ProteinContent',
        'RecipeServings']

recipes = pd.read_csv("../data/recipes.csv", usecols=cols)
reviews = pd.read_csv("../data/reviews.csv", usecols=["RecipeId", "Rating"])

# Aceiasi pasi ca in count_recipes
rated = reviews[reviews["Rating"] > 0]
counts = rated.groupby("RecipeId").size()
recipes["n_ratings"] = recipes["RecipeId"].map(counts).fillna(0)

nutrition = ["Calories", "FatContent", "SaturatedFatContent", "CholesterolContent",
             "SodiumContent", "CarbohydrateContent", "FiberContent",
             "SugarContent", "ProteinContent"]

subset = recipes[
    recipes[nutrition].notna().all(axis=1)
    & (recipes["Calories"] > 0)
    & recipes["RecipeServings"].notna()
    & (recipes["n_ratings"] >= 10)
]

print(f"Retete in subset:{len(subset)}")

# Ne uitam putin la distributie
print(subset[nutrition].describe(percentiles=[0.01, 0.5, 0.95, 0.99]).round(1).T)

# Verificam retetele cu un numar foarte mare de calorii
print("\nCalorii > 2000 pe porție:", (subset["Calories"] > 2000).sum())
print("Calorii > 5000 pe porție:", (subset["Calories"] > 5000).sum())
print("Porții > 50:", (subset["RecipeServings"] > 50).sum())

# Cele mai calorice rețete: ce sunt de fapt?
extreme = subset[subset["Calories"] > 2000].sort_values("Calories", ascending=False)
print(extreme[["Name", "Calories", "RecipeServings", "ProteinContent"]].head(20).to_string())

# Rețetele cu foarte multe porții
many = subset[subset["RecipeServings"] > 50].sort_values("RecipeServings", ascending=False)
print(many[["Name", "Calories", "RecipeServings"]].head(15).to_string())
