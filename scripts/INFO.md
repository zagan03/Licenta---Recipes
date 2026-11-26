# Explorarea si curatarea datelor (Food.com)

Document de lucru pentru folderul `scripts/`. Rezuma ce am aflat despre date, ce reguli de curatare am ales si de ce.

---

## 1. Datasetul

**Food.com - Recipes and Reviews** (Kaggle), fisiere folosite: `data/recipes.csv` si `data/reviews.csv`.

| Informatie | Valoare |
|---|---|
| Retete | 522.517 |
| Recenzii | 1.401.982 |
| Coloane in `recipes` | 28 |
| Coloane in `reviews` | 8 |

---

## 2. Scripturile din acest folder

| Script              | Ce face |
|---------------------|---|
| `inspect_data.py`   | Citeste doar primele 5000 de randuri din fiecare fisier si afiseaza coloanele, o reteta completa, valorile lipsa si distributia ratingurilor |
| `count_recipes.py`  | Citeste fisierele intregi (doar coloanele necesare) si numara cate retete raman la fiecare prag de recenzii |
| `explore_subset.py` | Reface subsetul si analizeaza distributia nutritiei, ca sa alegem pragurile de curatare |
| `clean_subset.py`   | Aplica regulile de curatare si salveaza subsetul in `data/recipes_subset.csv` si `data/reviews_subset.csv` |
| `check_servings.py` | Alege la intamplare 8 retete pentru a verifica daca numarul de calorii, micronutrienti si macronutrienti este pentru o portie.

---

## 3. Ce am aflat din primele 5000 de randuri

**Atentie:** primele 5000 de randuri sunt cele mai vechi (prima reteta e din 1999), deci procentele de mai jos pot arata diferit pe tot setul.
F
**Formatul datelor**

- Coloanele `RecipeIngredientParts`, `RecipeIngredientQuantities`, `Keywords`, `RecipeInstructions` si `Images` sunt in format de lista din R: `c("a", "b", "c")`. Vor trebui parsate.
- Ingredientele si cantitatile NU sunt mereu aliniate (listele au lungimi diferite). Lista de ingrediente poate fi incompleta (de exemplu lipseste ceapa, desi apare in instructiuni). Cantitatile nu au unitate de masura, deci nu le folosim.
- Timpii (`CookTime`, `PrepTime`, `TotalTime`) sunt in format ISO 8601, de exemplu `PT24H45M`.
- Ingredientele sunt normalizate (nume simple, de exemplu `granulated sugar`).

**Valori lipsa (in esantion)**

| Coloana | Lipsa |
|---|---|
| `CookTime` | 54,6% |
| `RecipeYield` | 70,1% |
| `RecipeServings` | 28,3% |
| `AggregatedRating` | 27,6% |
| `ReviewCount` | 26,2% |
| Coloanele de nutritie | 0% |

`ReviewCount` si `AggregatedRating` lipsesc, cel mai probabil, la retetele fara nicio recenzie.

**Ratingurile (esantion de 5000 de recenzii)**

| Rating | Numar |
|---|---|
| 0 | 437 |
| 1 | 135 |
| 2 | 96 |
| 3 | 281 |
| 4 | 1217 |
| 5 | 2834 |

Aproximativ 81% dintre recenzii au rating 4 sau 5.

**Ratingul 0 nu este un rating real.** Mesajele asociate sunt intrebari, sugestii sau comentarii lasate fara nota (uneori chiar pozitive). Il excludem din medii, din scorul ponderat si din antrenare.

---

## 4. Alegerea subsetului pentru POC

Pe tot fisierul, retetele cu nutritie si portii completate (si cu ratingurile de 0 excluse) raman astfel, in functie de pragul de recenzii:

| Prag de ratinguri reale | Retete ramase |
|---|---|
| Retete cu nutritie si portii complete (fara prag) | 337.685 |
| >= 5 | 38.682 |
| >= 10 | 15.247 |
| >= 15 | 8.573 |
| >= 20 | 5.622 |

**Alegere: minimum 10 ratinguri reale** (15.247 retete). Se incadreaza in tinta de 10.000 - 20.000 de retete pentru POC.

Aceasta alegere este doar pentru aplicatia demo. Pentru experimentele de ML (in special cold-start) vom folosi tot datasetul.

---

## 5. Valorile nutritionale in subset (inainte de curatare)

| | mean | std | min | 1% | 50% | 95% | 99% | max |
|---|---|---|---|---|---|---|---|---|
| Calories | 341.2 | 484.7 | 0.1 | 21.6 | 282.1 | 778.2 | 1257.9 | 38680.1 |
| FatContent | 17.1 | 31.8 | 0.0 | 0.0 | 12.3 | 46.9 | 84.3 | 2806.6 |
| SaturatedFatContent | 6.7 | 12.1 | 0.0 | 0.0 | 4.3 | 20.4 | 34.5 | 992.1 |
| CholesterolContent | 70.7 | 128.9 | 0.0 | 0.0 | 46.4 | 224.6 | 391.3 | 11823.8 |
| SodiumContent | 581.2 | 1463.1 | 0.0 | 1.5 | 363.0 | 1596.8 | 3105.2 | 113188.0 |
| CarbohydrateContent | 30.8 | 42.8 | 0.0 | 0.4 | 24.3 | 77.8 | 122.4 | 3564.4 |
| FiberContent | 2.6 | 3.4 | 0.0 | 0.0 | 1.7 | 8.4 | 14.9 | 147.0 |
| SugarContent | 11.1 | 18.9 | 0.0 | 0.0 | 4.9 | 40.9 | 72.5 | 507.2 |
| ProteinContent | 16.1 | 31.7 | 0.0 | 0.1 | 8.9 | 46.6 | 73.5 | 3270.3 |

**Cum se citeste:** percentila 99% = valoarea sub care se afla 99 din 100 de retete. La calorii, 99% dintre retete au cel mult 1257,9 kcal pe portie, dar maximul este 38.680. Salturile mari intre `99%` si `max` arata ca valorile absurde sunt o coada foarte subtire, nu o problema generala.

Mediana descrie mai bine o reteta tipica decat media, pentru ca media este trasa in sus de cateva valori extreme.

---

## 6. Valori extreme analizate

| Verificare | Numar (din 15.247) |
|---|---|
| Calorii > 2000 pe portie | 43 |
| Calorii > 5000 pe portie | 4 |
| Portii > 50 | 81 |

**Doua tipuri de retete cu calorii mari:**

1. **Retete de copt cu `RecipeServings = 1`** (de exemplu Fruitcake, 9436 kcal; No-Bake Cereal Bars, 5508 kcal). Probabil numarul de portii a fost completat gresit, iar caloriile reprezinta toata reteta.
2. **Valori de nutritie probabil gresite** (de exemplu Whiskey Grilled Baby Back Ribs, 38.680 kcal la 4 portii; Seasoned Goldfish Crackers, 30.933 kcal la 10 portii).

**Retete cu multe portii:** majoritatea sunt legitime (fursecuri, sosuri, relish-uri, amestecuri-cadou) si au calorii mici pe portie. Exceptie: Elephant Stew, cu 3500 de portii.

---

## 7. Regulile de curatare alese

Subsetul final se construieste astfel (pragurile sunt constante la inceputul lui `clean_subset.py`):

1. Toate coloanele de nutritie completate si `Calories > 0`.
2. `RecipeServings` completat.
3. Minimum 10 ratinguri reale (rating > 0).
4. **`Calories` <= 2.000 pe portie** (elimina 43 de retete, aproximativ 0,3%).
5. **`RecipeServings` <= 100** (elimina 8 retete, printre ele Elephant Stew si cateva sosuri sau relish-uri cu sute de portii).
6. Curatenie la nume: `&amp;` devine `&` (`html.unescape`).

Recenziile salvate sunt doar cele cu rating real, pentru retetele ramase in subset.

---

## 8. Ipoteze de lucru si limitari

**Caloriile si nutrientii sunt interpretati ca valori per portie.** Aceasta este o ipoteza de lucru, sustinuta de:

- numarul de calorii si nutrienti este strict pentru o portie, aceste rezultate sunt concluzionate din rularea script-ului `check_servings.py`
- distributia pe grupe de portii: mediana caloriilor nu creste odata cu numarul de portii (1-2 portii: 275; 3-4: 321; 5-8: 303; 9-16: 246; 17-100: 137);
- retete cu multe portii si calorii foarte mici (de exemplu fursecuri cu 120 de portii si aproximativ 54 kcal);
- un scraper de Food.com descrie campul `calories` ca fiind pe portie.

Nu am gasit o confirmare explicita in descrierea datasetului de pe Kaggle.

**Colesterolul si sodiul sunt in miligrame.** Presupunere rezonabila (mediana sodiului este 363), neconfirmata inca.

**De verificat:** coerenta caloriilor cu macronutrientii (4 kcal/g proteine, 4 kcal/g carbohidrati, 9 kcal/g grasimi). Daca raportul mediu dintre caloriile estimate si cele din coloana este aproape de 1, toate coloanele sunt pe aceeasi baza.

**Limitari cunoscute**

- Regula de 2.000 kcal taie doar extremele. Retetele de copt cu `RecipeServings = 1` si, de exemplu, 1.500 kcal raman in subset, pentru ca sunt sub prag.
- Pentru unele retete numarul de portii poate fi completat gresit, ceea ce afecteaza si valorile pe portie.
- Subsetul contine retete populare (minimum 10 ratinguri), deci nu reprezinta retetele cu putine recenzii.
- Filtrul de excludere a ingredientelor functioneaza doar pe lista de ingrediente din date, care poate fi incompleta.

---

## 9. Urmatorii pasi

1. Rularea `clean_subset.py` si verificarea numarului de retete ramase la fiecare pas.
2. Parsarea coloanelor in format R (`c("a", "b")`) in liste Python.
3. Salvarea subsetului curat si parsat.
4. Schema PostgreSQL (`recipes`, `reviews`, `app_users`, `app_ratings`) si importul.