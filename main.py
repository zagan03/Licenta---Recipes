import json
import pandas as pd

recipes = pd.read_csv("data/recipes_subset.csv")

print(recipes['TotalTime'].str.contains('D').sum())
