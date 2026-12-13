let currentPage = 1;

async function loadRecipes() {
    const filters = {
        page: currentPage,
        q: document.getElementById("q").value,
        max_calories: document.getElementById("max-calories").value,
        min_protein: document.getElementById("min-protein").value,
        exclude: document.getElementById("exclude").value,
    };
    try {
        const recipes = await getRecipes(filters);
        renderRecipes(recipes, "recipes");
        document.getElementById("page-number").textContent = `Pagina ${currentPage}`;
    } catch (error) {
        // daca API-ul nu raspunde sau da eroare, afisam un mesaj in pagina
        console.error(error);
        document.getElementById("recipes").innerHTML =
            "<p class='text-red-600'>Nu am putut incarca retetele. Verifica daca serverul ruleaza.</p>";
    }

}

const form = document.getElementById("search-form");
const nextButton = document.getElementById("next-page");
const prevButton = document.getElementById("prev-page");


form.addEventListener("submit", (event) => {
    event.preventDefault();
    currentPage = 1;
    loadRecipes();
});

nextButton.addEventListener("click", () => {
    currentPage++;
    loadRecipes();
});

prevButton.addEventListener("click", () => {
    if (currentPage === 1) return;
    currentPage--;
    loadRecipes();
});


loadRecipes();