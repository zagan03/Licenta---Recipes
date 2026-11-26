import pandas as pd

recipes = pd.read_csv("../data/recipes.csv",
                      usecols = ["RecipeId", "Calories", "ProteinContent", "FatContent",
                                 "CarbohydrateContent", "RecipeServings"])
reviews = pd.read_csv("../data/reviews.csv", usecols = ["RecipeId", "Rating"])
print("Retete:", recipes.shape[0], "| Recenzii: ", reviews.shape[0])

# Scoatem rating-urile de 0 = nu sunt rating-uri reale, ci doar comentarii ce pot fi pozitive/negative/neutre
rated = reviews[reviews["Rating"] > 0]

# Cate rating-uri reale are fiecare reteta?
counts = rated.groupby("RecipeId").size()
recipes["n_ratings"] = recipes["RecipeId"].map(counts).fillna(0)

# Pastram retetele cu calorii, proteine, fat, carbo si portii completate
ok = recipes[
    recipes["Calories"].notna() & (recipes["Calories"] > 0)
    & recipes["ProteinContent"].notna()
    & recipes["RecipeServings"].notna()
    & recipes["FatContent"].notna()
    & recipes["CarbohydrateContent"].notna()
]

print("Retete totale complete:", len(ok))

# Cate retete raman la fiecare prag de recenzii?

for prag in [5, 10, 15, 20, 25, 50]:
    print(f"Cel putin {prag} recenzii: ", (ok["n_ratings"] >= prag).sum())


'''
Rezultat:
Retete: 522517 | Recenzii:  1401982
Retete totale complete: 337685
Cel putin 5 recenzii:  38682
Cel putin 10 recenzii:  15247
Cel putin 15 recenzii:  8573
Cel putin 20 recenzii:  5622
Cel putin 25 recenzii:  4159
Cel putin 50 recenzii:  1555
'''