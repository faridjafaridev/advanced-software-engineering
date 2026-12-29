import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, PositiveInt


class Tool(BaseModel):
    name: str
    kind: str
    power: int


class Bag(BaseModel):
    player: str
    items: dict[str, int]
    tools: list[Tool]


class ExchangeRequest(BaseModel):
    player: str
    take: dict[str, PositiveInt] = {}
    give: dict[str, PositiveInt] = {}
    tool: Tool | None = None


class NotEnough(Exception):
    pass


class AlreadyOwned(Exception):
    pass


class InventoryService:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        with self.db() as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS items "
                "(player TEXT, name TEXT, amount INTEGER, PRIMARY KEY (player, name))"
            )
            db.execute(
                "CREATE TABLE IF NOT EXISTS tools "
                "(player TEXT, name TEXT, kind TEXT, power INTEGER, PRIMARY KEY (player, name))"
            )

    @contextmanager
    def db(self):
        db = sqlite3.connect(self.path, isolation_level=None)
        try:
            db.execute("BEGIN IMMEDIATE")
            yield db
            db.execute("COMMIT")
        except BaseException:
            if db.in_transaction:
                db.execute("ROLLBACK")
            raise
        finally:
            db.close()

    def bag(self, player: str) -> Bag:
        with self.db() as db:
            return self._read(db, player)

    def exchange(self, order: ExchangeRequest) -> Bag:
        # one transaction: all of it or nothing
        with self.db() as db:
            for name, amount in order.take.items():
                changed = db.execute(
                    "UPDATE items SET amount = amount - ? WHERE player = ? AND name = ? AND amount >= ?",
                    (amount, order.player, name, amount),
                ).rowcount
                if not changed:
                    raise NotEnough(name)
            for name, amount in order.give.items():
                db.execute(
                    "INSERT INTO items VALUES (?, ?, ?) "
                    "ON CONFLICT (player, name) DO UPDATE SET amount = amount + excluded.amount",
                    (order.player, name, amount),
                )
            if order.tool:
                try:
                    db.execute(
                        "INSERT INTO tools VALUES (?, ?, ?, ?)",
                        (order.player, order.tool.name, order.tool.kind, order.tool.power),
                    )
                except sqlite3.IntegrityError:
                    raise AlreadyOwned(order.tool.name)
            return self._read(db, order.player)

    def _read(self, db: sqlite3.Connection, player: str) -> Bag:
        items = db.execute("SELECT name, amount FROM items WHERE player = ? AND amount > 0", (player,))
        tools = db.execute("SELECT name, kind, power FROM tools WHERE player = ? ORDER BY power", (player,))
        return Bag(
            player=player,
            items=dict(items.fetchall()),
            tools=[Tool(name=n, kind=k, power=p) for n, k, p in tools.fetchall()],
        )


app = FastAPI(title="Inventory Service", description="Keeps the bag of every player.")
inventory = InventoryService(Path(os.getenv("DATA_DIR", "data")) / "inventory.db")


@app.get("/bag/{player}")
def bag(player: str) -> Bag:
    return inventory.bag(player)


@app.post("/exchange")
def exchange(request: ExchangeRequest) -> Bag:
    try:
        return inventory.exchange(request)
    except NotEnough as missing:
        raise HTTPException(409, f"Not enough {missing}")
    except AlreadyOwned as tool:
        raise HTTPException(409, f"You already have the {tool}")


@app.get("/health")
def health() -> dict:
    return {"service": "inventory", "status": "UP"}
