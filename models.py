from pydantic import BaseModel
from typing import List

class RecipeRequest(BaseModel):
    dish: str
    cuisine: str
    servings: int

class RecipeResponse(BaseModel):
    recipe: str
    cooking_time: str

class SubstituteRequest(BaseModel):
    ingredient: str
    dish: str

class SubstituteResponse(BaseModel):
    substitute: str

class FavoriteItem(BaseModel):
    dish: str
    cuisine: str
    recipe: str

class FavoritesList(BaseModel):
    favorites: List[FavoriteItem]