DROP TABLE IF EXISTS app_ratings, app_users, reviews, recipes CASCADE;

CREATE TABLE recipes (
	recipe_id INTEGER PRIMARY KEY,
	name text not null,
	date_published timestamp,
	description text,
	images jsonb,
	recipe_category text,
	keywords jsonb,
	recipe_ingredient_parts jsonb,
	calories real not null,
	fat_content real not null,
	saturated_fat_content real not null,
	cholesterol_content real not null,
	sodium_content real not null,
	carbohydrate_content real not null,
	fiber_content real not null,
	sugar_content real not null,
	protein_content real not null,
	recipe_servings real not null,
	recipe_instructions jsonb,
	n_ratings integer not null,
	total_minutes integer,
	avg_rating real,
	weighted_score real -- scorul ponderat in stil iMDB
);

CREATE TABLE reviews (
	review_id integer primary key,
	recipe_id integer not null references recipes(recipe_id),
	author_id integer not null,
	rating integer not null	 check (rating between 1 and 5),
	date_submitted timestamp
);

create table app_users (
	user_id serial primary key,
	name text not null,
	excluded_ingredients jsonb not null default '[]',
	max_calories_per_serving integer,
	min_protein_per_serving integer,
	goal text
);

create table app_ratings (
	user_id integer not null references app_users(user_id),
	recipe_id integer not null references recipes(recipe_id),
	rating integer not null check (rating between 1 and 5),
	created_at timestamp default now(),
	primary key (user_id, recipe_id)
);

CREATE INDEX idx_reviews_recipe ON reviews(recipe_id);
