from fastapi import FastAPI
import uvicorn
import os
from models import (
    RecipeRequest, RecipeResponse,
    SubstituteRequest, SubstituteResponse,
    FavoriteItem, FavoritesList
)
from google import genai
import json
import os

app = FastAPI()
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

FAVORITES_FILE = "favorites.json"

def load_favorites():
    if os.path.exists(FAVORITES_FILE):
        with open(FAVORITES_FILE, "r") as f:
            return json.load(f)
    return []

def save_favorites(favorites):
    with open(FAVORITES_FILE, "w") as f:
        json.dump(favorites, f, indent=2)


@app.post("/generate-recipe", response_model=RecipeResponse)
def generate_recipe(req: RecipeRequest):
    prompt = f"""
    Give a simple recipe for {req.dish} ({req.cuisine} cuisine) for {req.servings} servings.

    Start your response with EXACTLY this first line (fill in a realistic number):
    Cooking Time: X minutes

    Then on a new line, give the full recipe with ingredients and step-by-step instructions.
    """
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )
    full_text = response.text.strip()

    # Extract the cooking time line, fall back gracefully if format differs
    cooking_time = "Not specified"
    recipe_text = full_text
    lines = full_text.split("\n", 1)
    if lines[0].lower().startswith("cooking time:"):
        cooking_time = lines[0].replace("Cooking Time:", "").strip()
        recipe_text = lines[1].strip() if len(lines) > 1 else ""

    return RecipeResponse(recipe=recipe_text, cooking_time=cooking_time)


@app.post("/substitute", response_model=SubstituteResponse)
def substitute_ingredient(req: SubstituteRequest):
    prompt = f"I don't have {req.ingredient} for making {req.dish}. Suggest 2-3 good substitutes and briefly explain how each affects the result."
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )
    return SubstituteResponse(substitute=response.text)


@app.post("/favorites/add")
def add_favorite(item: FavoriteItem):
    favorites = load_favorites()
    favorites.append(item.model_dump())
    save_favorites(favorites)
    return {"message": "Added to favorites"}


@app.get("/favorites", response_model=FavoritesList)
def get_favorites():
    favorites = load_favorites()
    return FavoritesList(favorites=favorites)


@app.delete("/favorites/{index}")
def delete_favorite(index: int):
    favorites = load_favorites()
    if 0 <= index < len(favorites):
        favorites.pop(index)
        save_favorites(favorites)
        return {"message": "Removed"}
    return {"message": "Invalid index"}