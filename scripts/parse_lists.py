import json
import re
import pandas as pd


def parse_r_list(value):
    """Transforma c("a", "b") intr-o lista Python ["a", "b"].
    Valorile lipsa si character(0) devin lista goala []."""
    if pd.isna(value):
        return []
    items = re.findall(r'"((?:[^"\\]|\\.)*)"', value) # fie un caracter care nu e ghilimea și nu e bara inversa, fie o bara inversa urmata de orice caracter
    return [item.replace('\\"', '"') for item in items]


def iso_to_minutes(text):
    if pd.isna(text):
        return None
    minutes = re.search(r"(\d+)M", text)
    hours = re.search(r"(\d+)H", text)
    minutes = int(minutes.group(1)) if minutes else 0
    hours = int(hours.group(1)) if hours else 0

    return hours * 60 + minutes

recipes = pd.read_csv("../data/recipes_subset.csv")
print("Retete citite:", len(recipes))

# Coloanele in format R, pe care le transformam in liste
list_cols = ["RecipeIngredientParts", "Keywords", "RecipeInstructions", "Images"]

# Verificare: ghilimele scrise cu bara inversa (\") ar rupe un element in doua
for col in list_cols:
    n_escaped = recipes[col].str.contains('\\"', regex=False, na=False).sum()
    print(f"{col}: {n_escaped} valori cu ghilimele scapate")

for col in list_cols:
    # 1) text R -> lista Python, 2) lista -> text JSON, ca sa se poata salva in CSV
    recipes[col] = (recipes[col]
                    .apply(parse_r_list)
                    .apply(lambda items: json.dumps(items, ensure_ascii=False)))

# Transformam formatul time in total_minutes

recipes['TotalMinutes'] = recipes['TotalTime'].apply(iso_to_minutes)
recipes = recipes.drop(columns=["TotalTime"])
recipes['n_ratings'] = recipes['n_ratings'].astype(int)

recipes.to_csv("../data/recipes_subset_parsed.csv", index=False)
print("Salvat:", len(recipes), "retete")
print(recipes[["Name", "RecipeIngredientParts", "Images"]].head())
