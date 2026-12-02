import json
import re
import pandas as pd


def parse_r_list(value):
    """Transforma un text de forma c("a", "b") intr-o lista Python ["a", "b"]."""
    if pd.isna(value):
        return []
    items = re.findall(r'"([^"]+)"', value)
    return items
def parse_r_list(value):
    """Transforma c("a", "b") intr-o lista Python ["a", "b"].
    Valorile lipsa si character(0) devin lista goala []."""
    if pd.isna(value):
        return []
    items = re.findall(r'"((?:[^"\\]|\\.)*)"', value) # fie un caracter care nu e ghilimea și nu e bara inversa, fie o bara inversa urmata de orice caracter
    return [item.replace('\\"', '"') for item in items]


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

recipes.to_csv("../data/recipes_subset_parsed.csv", index=False)
print("Salvat:", len(recipes), "retete")
print(recipes[["Name", "RecipeIngredientParts", "Images"]].head())
