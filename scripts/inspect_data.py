import pandas as pd

# setari afisare

pd.set_option('display.max_columns', None)
pd.set_option("display.width", 200)
pd.set_option("display.max_colwidth", 80)
pd.set_option("display.max_colwidth", None)

# Retete

recipes = pd.read_csv('../data/recipes.csv', nrows = 5000)
print("\n== Forma tabelului ==")
print(recipes.shape) # 5000 randuri - 28 coloane

print("\n== Numele Coloanelor ==")
print(recipes.columns.tolist())

print("\n=== RECIPES: o reteta, coloana cu coloana ===")
print(recipes.iloc[0]) # la ingredients quantities numarul reprezinta numarul de cups of ingredient

print("\n=== RECIPES: Ce procent din fiecare coloana lipseste? ===")
print((recipes.isna().mean() * 100).round(1))

print("\n=== RECIPES: statistici la calorii si proteine ===")
print(recipes[["Calories", "ProteinContent"]].describe())

# Recenziile
reviews = pd.read_csv("../data/reviews.csv", nrows=5000)
print("\n=== REVIEWS: forma tabelului ===")
print(reviews.shape)
print("\n=== REVIEWS: numele coloanelor ===")
print(reviews.columns.tolist())
print("\n=== REVIEWS: primele 3 randuri ===")
print(reviews.head(3))
print("\n=== REVIEWS: distributia ratingurilor ===")
print(reviews["Rating"].value_counts().sort_index())


# Concluzii dupa output:
'''
1. Ingredientele, cantitatile, keyword-urile, instructiunile si imaginile au format R c('ing1','ing2','ing3')
2. Ingredientele sunt normalizate
3. Nutritia nu are valori lipsa, dar are valori absurde
4. Timpii sunt in format ISO: PT24H, PT45M
5. Caloriile sunt calculate per portie, in cazul in care lipseste numarul de portii, ar trebui sa eliminam complet reteta.
6. ReviewCount lipseste la 26.2% dintre retete, ideal ar fi sa le eliminam.
7. Rating-urile de 0 

La punctul 5: „dacă lipsește numărul de porții, eliminăm rețeta“ e o regulă bună, dar verificăm
 întâi pe date dacă la rețetele fără porții caloriile arată difeferit (de exemplu sunt mult mai 
 mari, pentru că ar fi pe toată rețeta).
'''

print(reviews[reviews['Rating'] == 0]['Review'].head(25))

# Rating-urile de 0 sunt date automat intrebarilor, deci nu inseamna ca produsul este de o calitate slaba daca are rating-ul 0, ci inseamna ca review-ul respectiv este o intrebare/sugestie.
