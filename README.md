# Sistem de recomandare de retete personalizate 
 
Proiect de licenta (Informatica, FMI). Aplicatie care recomanda retete in functie de preferintele si obiectivele nutritionale ale utilizatorului, pe datasetul Food.com.
 
Aceasta versiune este **POC-ul** (proof of concept): aplicatia de baza si un baseline de recomandare. Modelele de ML (collaborative filtering, content-based, hibrid) si evaluarea lor vin in etapa urmatoare.
 
## Ce face aplicatia
 
- **Retete:** cautare dupa nume (mai multe cuvinte, in orice ordine), filtre dupa calorii maxime, proteine minime si ingrediente excluse, paginare.
- **Profil:** obiectiv, maxim de calorii pe portie, minim de proteine pe portie, ingrediente excluse.
- **Recomandari:** top 10 retete dupa scorul ponderat, filtrate dupa profil, fara retetele deja notate.
- **Rating:** 1-5 stele direct pe cardul retetei, salvat in baza de date.
 

## Capturi de ecran

**Pagina de retete.** Retetele sunt ordonate dupa scorul ponderat.
![Pagina de retete](docs/screenshots/01-retete.png)

**Cautare cu filtre.** Cautare dupa "chicken", maxim 500 kcal si minim 40 g proteine pe portie, fara usturoi, ceapa si ciuperci.
![Cautare cu filtre](docs/screenshots/02-cautare-filtre.png)

**Rating.** Nota se da direct pe card si se salveaza in baza de date.
![Rating pe card](docs/screenshots/03-rating.png)

**Profil.** Obiectivul, limitele nutritionale si ingredientele excluse, folosite la recomandari.
![Profil](docs/screenshots/04-profil.png)

**Recomandari.** Top 10 dupa scor, filtrat dupa profil, fara retetele carora deja le-ai dat review.
![Recomandari](docs/screenshots/05-recomandari.png)

**Documentatia API** (Swagger, generata automat de FastAPI).
![Documentatia API](docs/screenshots/06-api-docs.png)

## Tehnologii
 
- **Date:** Python, pandas
- **Baza de date:** PostgreSQL
- **Backend:** FastAPI (serveste si API-ul `/api/...`, si paginile din `app/static/`)
- **Frontend:** HTML, JavaScript simplu, Tailwind (prin CDN)
 
## Structura
 
```
licenta/
├── app/
│   ├── main.py          endpoint-urile FastAPI
│   ├── db.py            conexiunea la PostgreSQL (citeste .env)
│   └── static/          paginile: retete, recomandari, profil
├── scripts/             curatarea datelor, importul, utilizatorul demo (detalii in scripts/INFO.md)
├── data/                CSV-urile (nu sunt pe GitHub, vezi pasul 4)
├── schema.sql           tabelele PostgreSQL
├── requirements.txt
└── .env.example         model pentru fisierul .env
```
 
## Instalare si rulare de la zero
 
Ai nevoie de **Python 3.11** si **PostgreSQL** (plus pgAdmin, optional).
 
**1. Cloneaza proiectul si creeaza mediul virtual**
```
git clone https://github.com/zagan03/Licenta---Recipes.git
cd Licenta---Recipes
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```
(Pe Linux/Mac: `source .venv/bin/activate`.)
 
Cand mediul e activ, in terminal apare `(.venv)` la inceputul randului. Toate comenzile de mai jos se ruleaza cu mediul activ, altfel apare `ModuleNotFoundError`.
 
Daca PowerShell refuza activarea ("running scripts is disabled on this system"), ruleaza inainte:
```
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```
 
**2. Fisierul `.env`**
 
Copiaza `.env.example` in `.env` si pune parola ta de PostgreSQL:
```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=licenta_retete
DB_USER=postgres
DB_PASSWORD=parola_ta
```
 
**3. Baza de date**
 
In pgAdmin: click dreapta pe *Databases* → *Create* → *Database* → `licenta_retete`. Apoi, pe baza noua, *Query Tool* → deschide `schema.sql` → *Execute* (F5).
 
`schema.sql` sterge si recreeaza toate tabelele, deci poate fi rulat de mai multe ori.
 
**4. Datele**
 
Descarca datasetul [Food.com - Recipes and Reviews](https://www.kaggle.com/datasets/irkaal/foodcom-recipes-and-reviews) de pe Kaggle si pune `recipes.csv` si `reviews.csv` in folderul `data/`.
 
**5. Curatarea, parsarea si importul**
 
Scripturile se ruleaza **din folderul `scripts/`** (caile catre date sunt de forma `../data/...`):
```
cd scripts
python clean_subset.py
python parse_lists.py
python import_data.py
python create_demo_user.py
cd ..
```
 
| Script | Ce face |
|---|---|
| `clean_subset.py` | pastreaza retetele cu nutritie completa si minimum 10 ratinguri reale, scoate valorile absurde → `recipes_subset.csv`, `reviews_subset.csv` |
| `parse_lists.py` | transforma listele din format R (`c("a", "b")`) in JSON si timpul (`PT1H30M`) in minute → `recipes_subset_parsed.csv` |
| `import_data.py` | importa retetele si recenziile in PostgreSQL, calculeaza media si scorul ponderat |
| `create_demo_user.py` | creeaza profilul demo (`user_id = 1`); daca exista deja, il readuce la valorile initiale |
 
`clean_subset.py` citeste fisierele mari, deci dureaza cateva minute.
 
Rezultat asteptat: **15.142 retete** si **434.538 recenzii** in baza de date.
 
**6. Serverul**
 
Din folderul principal al proiectului:
```
uvicorn app.main:app --reload
```
 
Apoi deschide **http://127.0.0.1:8000/**
 
Paginile trebuie deschise prin serverul FastAPI (portul 8000), nu cu previzualizarea din PyCharm sau cu dublu-click pe fisier, altfel cererile catre API nu ajung la backend.
 
Documentatia API-ului (Swagger): **http://127.0.0.1:8000/docs**
 
## API
 
| Metoda | Adresa | Ce face |
|---|---|---|
| GET | `/api/health` | numarul de retete (verificare rapida) |
| GET | `/api/recipes` | lista de retete; parametri optionali: `q`, `page`, `max_calories`, `min_protein`, `exclude` (ingrediente separate prin virgula) |
| GET | `/api/recipes/{id}` | detaliile unei retete |
| GET | `/api/profile` | profilul utilizatorului demo |
| PUT | `/api/profile` | modifica profilul |
| PUT | `/api/recipes/{id}/rating` | salveaza sau modifica ratingul (1-5) |
| GET | `/api/recommendations` | top 10 recomandari |
 
## Baseline-ul de recomandare
 
Retetele sunt ordonate dupa un scor ponderat (stil IMDb):
 
`scor = (v / (v + m)) * R + (m / (v + m)) * C`
 
- `v` = numarul de ratinguri ale retetei, `R` = media ei
- `C` = media globala a ratingurilor (4,697)
- `m` = 16, mediana numarului de ratinguri pe reteta
 
O reteta cu putine ratinguri este trasa spre media globala, ca sa nu ajunga prima doar pentru ca are un singur 5.
 
Recomandarile aplica pe acest top filtrele din profil si scot retetele pe care utilizatorul le-a notat deja.
 
## Limitari cunoscute
 
- **Un singur utilizator demo**, fara autentificare (`DEMO_USER_ID = 1` in backend).
- **Valorile nutritionale** sunt interpretate ca valori pe portie (verificat pe un esantion, nu confirmat explicit de dataset).
- **Filtrul de ingrediente excluse e aproximativ:** lista de ingrediente din date poate fi incompleta, iar potrivirea e partiala (`egg` prinde si eggplant). Nu se poate folosi pentru alergii.
- **Ratingurile sunt foarte mari:** 79% sunt de 5, deci diferentele dintre retete sunt mici.
 
Mai multe detalii despre date si curatare: `scripts/INFO.md`.
 