async function loadRecommendations() {
    try {
        const recipes = await getRecommendations();
        renderRecipes(recipes, "recommendations");
    } catch (error) {
        console.error(error);
        document.getElementById("recommendations").innerHTML =
            "<p class='text-red-600'>Nu am putut incarca retetele. Verifica daca serverul ruleaza.</p>";
    }

}

loadRecommendations();