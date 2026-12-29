import random
from collections import Counter

from fastapi import FastAPI
from pydantic import BaseModel, Field


class MineRequest(BaseModel):
    player: str
    pickaxe_power: int = Field(0, ge=0, le=5)


class MineResponse(BaseModel):
    player: str
    ores: dict[str, int]


class MiningService:
    # higher number = more common
    ORE_WEIGHTS = {"stone": 50, "coal": 25, "iron": 15, "gold": 7, "diamond": 3}

    def mine(self, player: str, pickaxe_power: int = 0) -> MineResponse:
        found = random.choices(
            list(self.ORE_WEIGHTS),
            weights=list(self.ORE_WEIGHTS.values()),
            k=1 + pickaxe_power,
        )
        return MineResponse(player=player, ores=dict(Counter(found)))


app = FastAPI(title="Mining Service", description="One hit on a rock, some ores back.")
mining = MiningService()


@app.post("/mine")
def mine(request: MineRequest) -> MineResponse:
    return mining.mine(request.player, request.pickaxe_power)


@app.get("/health")
def health() -> dict:
    return {"service": "mining", "status": "UP"}
