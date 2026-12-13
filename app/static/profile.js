async function loadProfile() {
    try {
        const profile = await getProfile();
        document.getElementById("name").value = profile.name;
        document.getElementById("goal").value = profile.goal;
        document.getElementById("max-calories").value = profile.max_calories_per_serving ?? "";
        document.getElementById("min-protein").value = profile.min_protein_per_serving ?? "";
        document.getElementById("excluded").value = profile.excluded_ingredients.join(", ");
    } catch (error) {
        console.error(error);
        const message = document.getElementById("profile-message");
        message.textContent = "Nu am putut incarca profilul. Verifica daca serverul ruleaza.";
        message.classList.add("text-red-600");
    }
}
async function saveProfile(event) {
    event.preventDefault();
    const name = document.getElementById("name").value;
    const goal = document.getElementById("goal").value;
    const maxCaloriesText = document.getElementById("max-calories").value;
    const max_calories_per_serving = maxCaloriesText === "" ? null : Number(maxCaloriesText);
    const minProteinText = document.getElementById("min-protein").value;
    const min_protein_per_serving = minProteinText === "" ? null : Number(minProteinText);
    const excluded_ingredients = document.getElementById("excluded").value.split(",").map(x => x.trim()).filter(x => x !== "");
    const profile = {
        "name": name,
        "excluded_ingredients": excluded_ingredients,
        "max_calories_per_serving": max_calories_per_serving,
        "min_protein_per_serving": min_protein_per_serving,
        "goal": goal
    }
        const message = document.getElementById("profile-message");
    try {
    await updateProfile(profile);
    message.textContent = "Profil salvat ✓";
    message.classList.remove("text-red-600");
    message.classList.add("text-green-600");
    } catch (error) {
    console.error(error);
    message.textContent = "Nu am putut salva datele! Te rugam reincearca!";
    message.classList.remove("text-green-600");
    message.classList.add("text-red-600");
    }
}

document.getElementById("profile-form").addEventListener("submit", saveProfile);
loadProfile();