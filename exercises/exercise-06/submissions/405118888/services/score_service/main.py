import os
import sqlite3
from contextlib import closing
from pathlib import Path

from fastapi import FastAPI
from pydantic import BaseModel


class ScoreRequest(BaseModel):
    player: str
    ores: dict[str, int] = {}
    power: int = 0
    won: bool | None = None


class ScoreResponse(BaseModel):
    player: str
    gained: int
    xp: int
    rank: str


class ScoreService:
    ORE_XP = {"stone": 1, "coal": 2, "iron": 5, "gold": 8, "diamond": 20}
    WIN_BONUS = 50
    RANKS = [(700, "Diamond Legend"), (300, "Gold Hero"), (100, "Iron Adventurer"), (0, "Wood Rookie")]

    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS scores (player TEXT PRIMARY KEY, xp INTEGER)")

    def points(self, ores: dict[str, int], power: int, won: bool | None) -> int:
        mined = sum(self.ORE_XP.get(ore, 0) * n for ore, n in ores.items())
        return mined + power * 2 + (self.WIN_BONUS if won else 0)

    def rank(self, xp: int) -> str:
        return next(name for minimum, name in self.RANKS if xp >= minimum)

    def add(self, request: ScoreRequest) -> ScoreResponse:
        gained = self.points(request.ores, request.power, request.won)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute(
                "INSERT INTO scores VALUES (?, ?) ON CONFLICT (player) DO UPDATE SET xp = xp + excluded.xp",
                (request.player, gained),
            )
        return self.of(request.player, gained)

    def of(self, player: str, gained: int = 0) -> ScoreResponse:
        with closing(sqlite3.connect(self.path)) as db:
            row = db.execute("SELECT xp FROM scores WHERE player = ?", (player,)).fetchone()
        xp = row[0] if row else 0
        return ScoreResponse(player=player, gained=gained, xp=xp, rank=self.rank(xp))


app = FastAPI(title="Score Service", description="Counts XP and gives a rank.")
score = ScoreService(Path(os.getenv("DATA_DIR", "data")) / "score.db")


@app.post("/score")
def add_score(request: ScoreRequest) -> ScoreResponse:
    return score.add(request)


@app.get("/score/{player}")
def get_score(player: str) -> ScoreResponse:
    return score.of(player)


@app.get("/health")
def health() -> dict:
    return {"service": "score", "status": "UP"}
