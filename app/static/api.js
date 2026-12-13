// Functiile care vorbesc cu backendul (FastAPI)

async function getRecipes(filters) {
    const params = new URLSearchParams();
    for (const [key, value] of Object.entries(filters)) {
        if (value !== "" && value !== null && value !== undefined) {
            params.append(key, value);
        }
    }

    const response = await fetch("/api/recipes?" + params);
    if (!response.ok) {
        throw new Error("Eroare la API: " + response.status);
    }
    const data = await response.json();
    return data.recipes;
}

async function setRating(recipeId, rating) {
    const response = await fetch(`/api/recipes/${recipeId}/rating`, {
        method: "PUT",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({rating: rating}),
    });
    if (!response.ok) {
        throw new Error("Eroare la API: " + response.status);
    }
}