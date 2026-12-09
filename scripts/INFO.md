# Explorarea si curatarea datelor (Food.com)

Document de lucru pentru folderul `scripts/`. Rezuma ce am aflat despre date, ce reguli de curatare am ales si de ce, plus importul in PostgreSQL.

---

## 1. Datasetul

**Food.com - Recipes and Reviews** (Kaggle, `irkaal`), fisiere folosite: `data/recipes.csv` si `data/reviews.csv`.

| Informatie | Valoare |
|---|---|
| Retete | 522.517 |
| Recenzii | 1.401.982 |
| Ratinguri reale (rating > 0) | 1.325.734 |
| Utilizatori cu cel putin un rating real | 234.635 |
| Coloane in `recipes` | 28 |
| Coloane in `reviews` | 8 |

---

## 2. Scripturile din acest folder

Toate scripturile se ruleaza din folderul `scripts/` (caile catre date sunt de forma `../data/...`).

| Script | Ce face |
|---|---|
| `inspect_data.py` | Citeste doar primele 5000 de randuri din fiecare fisier si afiseaza coloanele, o reteta completa, valorile lipsa si distributia ratingurilor |
| `count_recipes.py` | Citeste fisierele intregi (doar coloanele necesare) si numara cate retete raman la fiecare prag de recenzii |
| `explore_subset.py` | Reface subsetul si analizeaza distributia nutritiei, ca sa alegem pragurile de curatare |
| `check_reviews.py` | Statistici pe utilizatori (cate ratinguri are fiecare) si pe ani |
| `check_servings.py` | Alege la intamplare 8 retete pentru a verifica daca valorile nutritionale sunt pentru o portie |
| `clean_subset.py` | Aplica regulile de curatare si salveaza `data/recipes_subset.csv` si `data/reviews_subset.csv` |
| `parse_lists.py` | Transforma coloanele in format R in liste (salvate ca text JSON) si timpul ISO 8601 in minute; salveaza `data/recipes_subset_parsed.csv` |
| `import_data.py` | Importa subsetul in PostgreSQL si calculeaza `avg_rating` si `weighted_score` |
| `create_demo_user.py` | Creeaza (sau readuce la valorile initiale) utilizatorul demo al aplicatiei |

Ordinea de rulare de la zero: `clean_subset.py` → `parse_lists.py` → `schema.sql` (in pgAdmin) → `import_data.py` → `create_demo_user.py`.

---

## 3. Ce am aflat din primele 5000 de randuri

**Atentie:** primele 5000 de randuri sunt cele mai vechi (prima reteta e din 1999), deci procentele de mai jos pot arata diferit pe tot setul.

**Formatul datelor**

- Coloanele `RecipeIngredientParts`, `RecipeIngredientQuantities`, `Keywords`, `RecipeInstructions` si `Images` sunt in format de lista din R: `c("a", "b", "c")`. Uneori un singur element apare ca text simplu, fara `c(...)`; `character(0)` inseamna lista goala; `NA` apare fara ghilimele.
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

## 4. Utilizatorii (`check_reviews.py`, pe tot setul)

| Utilizatori cu cel putin... | Numar |
|---|---|
| 1 rating real | 234.635 |
| 2 ratinguri | 66.425 |
| 5 ratinguri | 26.400 |
| 10 ratinguri | 14.544 |
| 20 ratinguri | 7.938 |

- Mediana este 1 rating real pe utilizator, deci majoritatea utilizatorilor au o singura interactiune.
- Ratingurile acopera anii 2000-2020, cu un maxim in 2008 (aproximativ 195.000) si scadere dupa.
- Datele ajung pentru un split temporal si pentru analiza cold-start. Pentru collaborative filtering vor fi putine date la majoritatea utilizatorilor.

---

## 5. Alegerea subsetului pentru POC

Pe tot fisierul, retetele cu nutritie si portii completate (si cu ratingurile de 0 excluse) raman astfel, in functie de pragul de recenzii:

| Prag de ratinguri reale | Retete ramase |
|---|---|
| Retete cu nutritie si portii complete (fara prag) | 337.685 |
| >= 5 | 38.682 |
| >= 10 | 15.247 |
| >= 15 | 8.573 |
| >= 20 | 5.622 |

**Alegere: minimum 10 ratinguri reale** (15.247 retete inainte de restul curatarii). Se incadreaza in tinta de 10.000 - 20.000 de retete pentru POC.

Aceasta alegere este doar pentru aplicatia demo. Pentru experimentele de ML (in special cold-start) vom folosi un set mai mare.

---

## 6. Valorile nutritionale in subset (inainte de curatare)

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

## 7. Valori extreme analizate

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

## 8. Regulile de curatare (`clean_subset.py`)

Pragurile sunt constante la inceputul scriptului: `MIN_RATINGS = 10`, `MAX_CALORIES = 2000`, `MAX_SERVINGS = 100`.

| Pas | Retete ramase |
|---|---|
| La inceput | 522.517 |
| Nutritie completa, `Calories > 0`, `RecipeServings` completat | 337.685 |
| Minimum 10 ratinguri reale | 15.247 |
| `Calories` <= 2.000 pe portie (-43) | 15.204 |
| `RecipeServings` <= 100 (-8, printre ele Elephant Stew) | 15.196 |
| Fara retete cu lista de ingrediente goala, `character(0)` (-54) | **15.142** |

Alte reguli:

- Numele se curata cu `html.unescape` (`&amp;` devine `&`, `&quot;` devine `"`).
- `reviews_subset.csv` contine doar ratingurile reale (> 0) ale retetelor pastrate: **434.538 de recenzii**.
- `RecipeIngredientQuantities` nu se mai pastreaza.
- Retetele fara imagini (aproximativ 1.300) se pastreaza; in frontend se afiseaza o imagine de inlocuire.

---

## 9. Parsarea (`parse_lists.py`)

- Functia `parse_r_list` extrage elementele cu `re.findall` si pattern-ul `r'"((?:[^"\\]|\\.)*)"'`, apoi inlocuieste `\"` cu `"`. Valorile `NaN` si `character(0)` devin `[]`.
- **Bug gasit si rezolvat:** 1.087 de retete aveau `\"` in instructiuni (de exemplu `1/8\" thickness`), pe care varianta simpla `"([^"]+)"` le-ar fi taiat in doua.
- Fiecare lista se salveaza in CSV ca **text JSON** (`json.dumps(..., ensure_ascii=False)`) si se citeste inapoi cu `json.loads`. Verificat: toate cele 4 coloane (`RecipeIngredientParts`, `Keywords`, `RecipeInstructions`, `Images`) sunt JSON valid pe toate cele 15.142 de retete.
- Functia `iso_to_minutes` transforma `TotalTime` (de exemplu `PT1H30M`) in minute, in coloana `TotalMinutes`; `TotalTime` se sterge. Verificat: nicio reteta nu are zile (`D`) in format.
- `n_ratings` se converteste la `int`.

---

## 10. Importul in PostgreSQL

**Baza de date:** `licenta_retete`. Datele de conectare sunt in `.env` (ignorat de Git). Structura tabelelor este in `schema.sql`, in radacina proiectului, care incepe cu `DROP TABLE IF EXISTS ...`, ca sa poata fi rulat de mai multe ori.

| Tabel | Continut |
|---|---|
| `recipes` | retetele (listele ca JSONB, nutritia ca REAL NOT NULL, `total_minutes`, `n_ratings`, `avg_rating`, `weighted_score`) |
| `reviews` | ratingurile istorice din dataset, legate de `recipes` prin cheie straina; rating intre 1 si 5 (CHECK) |
| `app_users` | profilul utilizatorului aplicatiei: ingrediente excluse (JSONB), maxim de calorii pe portie, minim de proteine pe portie, obiectiv |
| `app_ratings` | ratingurile date in aplicatie; cheie primara (`user_id`, `recipe_id`), deci o singura nota per reteta |

Indexul `idx_reviews_recipe` pe `reviews(recipe_id)` accelereaza calculele pe recenziile unei retete.

**`import_data.py`**, in ordine:

1. Goleste tabelele (`TRUNCATE recipes, reviews CASCADE`). Atentie: goleste si `app_ratings`.
2. Insereaza retetele, apoi recenziile, cu `execute_values` (inserare in loturi). Coloanele sunt redenumite in `snake_case` printr-un dictionar.
3. Calculeaza `avg_rating` (media ratingurilor fiecarei retete).
4. Calculeaza `weighted_score`.

**Verificari:** 15.142 de retete si 434.538 de recenzii in baza de date; `SUM(n_ratings)` = 434.538, deci `n_ratings` si recenziile sunt consecvente.

**Utilizatorul demo** (`create_demo_user.py`) are mereu `user_id = 1` (constanta `DEMO_USER_ID`). Daca exista deja, scriptul ii readuce datele la valorile din script (`UPDATE`), in loc sa creeze un duplicat.

---

## 11. Scorul ponderat (baseline de popularitate)

`weighted_score = (v / (v + m)) * R + (m / (v + m)) * C`

| Simbol | Semnificatie | Valoare |
|---|---|---|
| `v` | numarul de ratinguri ale retetei | `n_ratings` |
| `R` | media retetei | `avg_rating` |
| `C` | media globala a ratingurilor reale | **4,697** |
| `m` | pragul de incredere | **16** |

**Alegerea lui `m`:** percentilele lui `n_ratings` in subset sunt 12 (25%), 16 (50%) si 26 (75%). Am ales `m = 16`, adica mediana: o reteta cu un numar obisnuit de ratinguri are 50% pondere pe media ei si 50% pe media globala. La evaluarea baseline-ului pot incerca si alte valori.

**Verificarea topului:**

- Primele 10 retete au medii intre 4,95 si 5,0 si intre 71 si 615 ratinguri (prima: Bacon Lattice Tomato Muffins #RSC, 192 de ratinguri, scor 4,977). Nicio reteta cu putine ratinguri nu e in top.
- La coada, retetele cu putine ratinguri si medie mica sunt trase spre `C` (Pressure Cooker Chicken and Rice: medie 2,2 din 10 ratinguri, scor 3,74). Cele cu multe ratinguri raman jos (Simple Vanilla Cupcakes: medie 3,6 din 225 de ratinguri, scor 3,67).

**De verificat mai tarziu:**

- Mai multe retete din top au etichete de concurs (`#RSC`, `#SP5`). Poate au ratinguri umflate.
- La coada clasamentului apar multe retete healthy, sugar-free, low carb si vegane. De comparat media ratingurilor pentru eticheta Healthy cu restul.

---

## 12. Distributia ratingurilor in subset (din PostgreSQL)

| Rating | Numar | Procent |
|---|---|---|
| 1 | 4.940 | 1,1% |
| 2 | 5.555 | 1,3% |
| 3 | 14.755 | 3,4% |
| 4 | 65.932 | 15,2% |
| 5 | 343.356 | 79,0% |

**Ce inseamna pentru ML:**

- Prezicerea notei exacte nu prea are sens: un model care prezice mereu 4,7 ar avea deja o eroare mica (RMSE).
- Daca „apreciat” inseamna rating >= 4, intra 94% din ratinguri.
- Mai util: feedback implicit (conteaza ca utilizatorul a ales reteta, nu nota) si metrici pe top (Precision@10, NDCG@10). Asa fac si articolele pe Allrecipes si Food.com (ex. Trattner & Elsweiler 2017).

---

## 13. Ipoteze de lucru si limitari

**Caloriile si nutrientii sunt interpretati ca valori per portie.** Aceasta este o ipoteza de lucru, sustinuta de:

- verificarea manuala a 8 retete (`check_servings.py`): caloriile estimate din macronutrienti (4 kcal/g proteine, 4 kcal/g carbohidrati, 9 kcal/g grasimi) sunt apropiate de `Calories` la toate cele 8 (diferente intre -2% si +12%), deci toate coloanele sunt pe aceeasi baza;
- distributia pe grupe de portii: mediana caloriilor nu creste odata cu numarul de portii (1-2 portii: 275; 3-4: 321; 5-8: 303; 9-16: 246; 17-100: 137);
- retete cu multe portii si calorii foarte mici (de exemplu fursecuri cu 120 de portii si aproximativ 54 kcal);
- un scraper de Food.com descrie campul `calories` ca fiind pe portie.

Nu am gasit o confirmare explicita in descrierea datasetului de pe Kaggle.

**Colesterolul si sodiul sunt in miligrame.** Presupunere rezonabila (mediana sodiului este 363), neconfirmata inca.

**Limitari cunoscute**

- Regula de 2.000 kcal taie doar extremele. Retetele de copt cu `RecipeServings = 1` si, de exemplu, 1.500 kcal raman in subset, pentru ca sunt sub prag.
- Pentru unele retete numarul de portii poate fi completat gresit, ceea ce afecteaza si valorile pe portie.
- Subsetul contine retete populare (minimum 10 ratinguri), deci nu reprezinta retetele cu putine recenzii.
- Filtrul de excludere a ingredientelor e aproximativ, nu merge pentru alergii:
  - lista de ingrediente poate fi incompleta;
  - potrivirea e partiala (`ILIKE`), deci uneori exclude prea mult: `egg` prinde si eggplant, `milk` prinde si coconut milk. Am preferat sa exclud mai mult decat prea putin. Ca sa fie exact ar trebui grupate ingredientele pe categorii.

---

## 14. Urmatorii pasi

1. FastAPI (`app/`): detaliile unei retete, profilul, ratingul, recomandarile baseline. Listarea, cautarea si filtrele sunt gata.
2. Frontendul si testarea fluxului complet de la zero.
3. README cu pasii de rulare.
4. Dupa POC: scorul de sanatate, evaluarea baseline-ului (split temporal, Precision@10, NDCG@10), apoi modelele de ML.