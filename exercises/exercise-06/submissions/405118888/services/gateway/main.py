from pathlib import Path
from typing import Annotated, Literal

from fastapi import FastAPI, Query, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, StringConstraints

from .client import ServiceClient, ServiceOffline, ServiceRefused
from .control import Control
from .game import Game
from .registry import ServiceRegistry

STATIC = Path(__file__).parent / "static"
PlayerName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=20)]

app = FastAPI(title="Gateway", description="The only service the browser talks to.")
client = ServiceClient(ServiceRegistry())
game = Game(client)
control = Control(client)


class PlayerRequest(BaseModel):
    player: PlayerName


class CraftRequest(PlayerRequest):
    recipe: str


class BuyRequest(PlayerRequest):
    product: str


class SwitchRequest(PlayerRequest):
    on: bool


class TurnRequest(BaseModel):
    action: Literal["attack", "block"]


@app.exception_handler(ServiceOffline)
async def offline(_: Request, error: ServiceOffline) -> JSONResponse:
    return JSONResponse({"error": str(error), "offline": error.service}, 503)


@app.exception_handler(ServiceRefused)
async def refused(_: Request, error: ServiceRefused) -> JSONResponse:
    return JSONResponse({"error": str(error)}, error.status)


@app.get("/api/state")
async def state(player: Annotated[PlayerName, Query()]) -> dict:
    return await game.state(player)


@app.get("/api/log")
async def log(calls: int = 0, output: int = 0) -> dict:
    return {
        "calls": [call for call in client.calls if call["id"] > calls],
        "output": await control.output(output),
    }


@app.post("/api/services/{service}")
async def switch_service(service: str, request: SwitchRequest) -> dict:
    return await control.switch(service, request.on, request.player)


@app.post("/api/mine")
async def mine(request: PlayerRequest) -> dict:
    return await game.mine(request.player)


@app.get("/api/recipes")
async def recipes() -> list[dict]:
    return await client.get("crafting", "/recipes")


@app.post("/api/craft")
async def craft(request: CraftRequest) -> dict:
    return await game.craft(request.player, request.recipe)


@app.get("/api/catalog")
async def catalog() -> dict:
    return await client.get("shop", "/catalog")


@app.post("/api/sell")
async def sell(request: PlayerRequest) -> dict:
    return await game.sell(request.player)


@app.post("/api/buy")
async def buy(request: BuyRequest) -> dict:
    return await game.buy(request.player, request.product)


@app.post("/api/fights")
async def start_fight(request: PlayerRequest) -> dict:
    return await game.start_fight(request.player)


@app.post("/api/fights/{fight_id}/turn")
async def fight_turn(fight_id: str, request: TurnRequest) -> dict:
    return await game.fight_turn(fight_id, request.action)


@app.get("/health")
def health() -> dict:
    return {"service": "gateway", "status": "UP"}


@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(STATIC / "index.html")


app.mount("/static", StaticFiles(directory=STATIC), name="static")
