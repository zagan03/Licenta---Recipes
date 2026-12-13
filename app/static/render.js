// Salveaza ratingul si coloreaza stelele cardului
async function rateRecipe(recipeId, rating) {
    try {
        await setRating(recipeId, rating); // doar api.js comunica cu backend-ul

        // cele 5 stele ale acestei retete (in cod sunt in ordine inversa: 5, 4, 3, 2, 1)
        const buttons = document.querySelectorAll(`#stars-${recipeId} button`);
        buttons.forEach((button, index) => {
            const starNumber = 5 - index;   // index 0 = steaua 5, index 4 = steaua 1
            if (starNumber <= rating) {
                button.classList.remove("text-gray-300");
                button.classList.add("text-yellow-400");
            } else {
                button.classList.remove("text-yellow-400");
                button.classList.add("text-gray-300");
            }
        });

        document.getElementById(`saved-${recipeId}`).textContent = "Salvat ✓";
    } catch (error) {
        console.error(error);
        alert("Nu am putut salva ratingul.");
    }
}

// Deseneaza o lista de retete ca niste carduri in containerul cu id-ul dat
function renderRecipes(recipes, containerId) {
    const container = document.getElementById(containerId);
    container.innerHTML = "";

    if (recipes.length === 0) {
        container.innerHTML = "<p>Nicio reteta gasita!</p>";
        return;
    }

    for (const recipe of recipes) {
        // valorile care trebuie pregatite inainte de afisare
        const image = recipe.images.length > 0
            ? recipe.images[0]
            : "placeholder.png";
        const time = recipe.total_minutes != null ? `${recipe.total_minutes} min` : "-";
        const calories = Math.round(recipe.calories);
        const protein = Math.round(recipe.protein_content);
        const rating = recipe.avg_rating.toFixed(1);

        // stelele se genereaza invers (5 -> 1), iar flex-row-reverse le afiseaza 1 -> 5;
        // asa, peer-hover coloreaza si stelele din stanga celei de sub mouse
        let stars = "";
        for (let i = 5; i >= 1; i--) {
            stars += `<button onclick="rateRecipe(${recipe.recipe_id}, ${i})"
                class="peer text-2xl text-gray-300 hover:text-yellow-400 peer-hover:text-yellow-400 transition-transform hover:scale-125">★</button>`;
        }

        container.innerHTML += `
            <div class="bg-white rounded shadow overflow-hidden">
                <img src="${image}" class="w-full h-48 object-cover">
                <div class="p-4">
                    <h2 class="font-semibold text-lg">${recipe.name}</h2>
                    <p class="text-sm text-gray-500">${recipe.recipe_category ?? ""}</p>
                    <p class="text-sm mt-2">${calories} kcal · ${protein} g proteine · ${time}</p>
                    <p class="text-sm mt-1">⭐ ${rating} (${recipe.n_ratings} ratinguri)</p>
                    <div class="mt-2 flex items-center gap-2">
                        <div class="flex flex-row-reverse justify-end gap-1" id="stars-${recipe.recipe_id}">
                            ${stars}
                        </div>
                        <span class="text-sm text-green-600" id="saved-${recipe.recipe_id}"></span>
                    </div>
                </div>
            </div>
        `;
    }
}