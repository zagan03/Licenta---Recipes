import pandas as pd

nutrition = ["Calories", "FatContent", "CarbohydrateContent", "ProteinContent"]

recipes = pd.read_csv("../data/recipes.csv",
                      usecols=["RecipeId", "Name", "RecipeServings", "RecipeIngredientParts",
                               "RecipeIngredientQuantities", "RecipeInstructions"] + nutrition)

# Pastram retete cu date complete, intre 2 si 8 portii si calorii normale
ok = recipes[
    recipes[nutrition].notna().all(axis=1)
    & recipes["RecipeServings"].between(2, 8)
    & (recipes["Calories"] > 0) & (recipes["Calories"] <= 2000)
].copy()


# Aproximam numarul de ingrediente numarand virgulele din lista in format R
ok["n_ing"] = ok["RecipeIngredientParts"].str.count(",") + 1

# Alegem doar rețete simple (3-5 ingrediente)
simple = ok[ok["n_ing"].between(3, 5)]

# 8 rețete la întâmplare (random_state fix, ca să primești aceleași de fiecare dată)
sample = simple.sample(8, random_state=42)

for _, r in sample.iterrows():
    # Caloriile reconstituite din macronutrienți: 4*proteine + 4*carbohidrați + 9*grăsimi
    estimate = 4 * r["ProteinContent"] + 4 * r["CarbohydrateContent"] + 9 * r["FatContent"]
    print("=" * 70)
    print(f"{r['Name']}  (RecipeId {r['RecipeId']})")
    print(f"Porții: {r['RecipeServings']}")
    print(f"Calories: {r['Calories']}  | estimate din macro: {estimate:.0f}")
    print(f"Proteine: {r['ProteinContent']} | Grăsimi: {r['FatContent']} | Carbo: {r['CarbohydrateContent']}")
    print("Ingrediente:", r["RecipeIngredientParts"])
    print("Cantități:  ", r["RecipeIngredientQuantities"])
    print("Instrucțiuni:", str(r["RecipeInstructions"])[:400])