from fastapi import FastAPI, HTTPException
from pydantic import BaseModel


class Recipe(BaseModel):
    name: str
    power: int
    cost: dict[str, int]


class CraftRequest(BaseModel):
    recipe: str
    ores: dict[str, int]


class CraftingService:
    RECIPES = [
        Recipe(name="Stone Sword", power=3, cost={"stone": 5}),
        Recipe(name="Iron Sword", power=6, cost={"iron": 4, "coal": 2}),
        Recipe(name="Gold Sword", power=8, cost={"gold": 4, "coal": 3}),
        Recipe(name="Diamond Sword", power=11, cost={"diamond": 3, "iron": 2}),
    ]

    def find(self, name: str) -> Recipe | None:
        return next((r for r in self.RECIPES if r.name == name), None)

    def can_afford(self, ores: dict[str, int], cost: dict[str, int]) -> bool:
        return all(ores.get(ore, 0) >= amount for ore, amount in cost.items())


app = FastAPI(title="Crafting Service", description="Knows the recipes and what they cost.")
crafting = CraftingService()


@app.get("/recipes")
def recipes() -> list[Recipe]:
    return crafting.RECIPES


# only checks the cost, the ores are removed by the inventory service
@app.post("/craft")
def craft(request: CraftRequest) -> Recipe:
    recipe = crafting.find(request.recipe)
    if recipe is None:
        raise HTTPException(404, "There is no recipe with that name")
    if not crafting.can_afford(request.ores, recipe.cost):
        raise HTTPException(409, f"Not enough ores for a {recipe.name}")
    return recipe


@app.get("/health")
def health() -> dict:
    return {"service": "crafting", "status": "UP"}
