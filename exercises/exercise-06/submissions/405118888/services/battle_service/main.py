import random
from typing import Literal
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

HERO_HP = 20


class Monster(BaseModel):
    name: str
    power: int
    hp: int
    reward: int


class FightRequest(BaseModel):
    player: str
    sword_power: int = Field(1, ge=1)
    shield_power: int = Field(0, ge=0)


class TurnRequest(BaseModel):
    action: Literal["attack", "block"]


class Fight(BaseModel):
    id: str
    player: str
    monster: Monster
    sword_power: int
    shield_power: int
    hero_hp: int = HERO_HP
    monster_hp: int
    charged: bool = False
    status: Literal["ongoing", "won", "lost"] = "ongoing"
    dealt: int = 0
    taken: int = 0


class FightOver(Exception):
    pass


class BattleService:
    MONSTERS = [
        Monster(name="Skeleton Minion", power=2, hp=10, reward=10),
        Monster(name="Skeleton Rogue", power=4, hp=14, reward=20),
        Monster(name="Skeleton Mage", power=6, hp=18, reward=35),
        Monster(name="Skeleton Warrior", power=8, hp=24, reward=60),
    ]

    def __init__(self):
        self.fights: dict[str, Fight] = {}

    def start(self, request: FightRequest) -> Fight:
        # weak swords only meet the first two monsters
        strongest = 2 if request.sword_power < 6 else 4
        monster = random.choice(self.MONSTERS[:strongest])
        fight = Fight(
            id=uuid4().hex[:8],
            player=request.player,
            monster=monster,
            sword_power=request.sword_power,
            shield_power=request.shield_power,
            monster_hp=monster.hp,
        )
        # one fight per player
        self.fights = {key: old for key, old in self.fights.items() if old.player != fight.player}
        self.fights[fight.id] = fight
        return fight

    def turn(self, fight_id: str, action: str) -> Fight:
        fight = self.fights[fight_id]
        if fight.status != "ongoing":
            raise FightOver

        fight.dealt = fight.taken = 0
        if action == "attack":
            damage = fight.sword_power // 2 + random.randint(1, 4)
            fight.dealt = damage * 3 // 2 if fight.charged else damage
            fight.monster_hp = max(0, fight.monster_hp - fight.dealt)
        # blocking makes the next attack stronger
        fight.charged = action == "block"

        if fight.monster_hp == 0:
            fight.status = "won"
            return fight

        hit = fight.monster.power // 2 + random.randint(1, 3)
        if action == "block":
            hit = max(0, hit // 2 - fight.shield_power)
        fight.taken = hit
        fight.hero_hp = max(0, fight.hero_hp - hit)
        if fight.hero_hp == 0:
            fight.status = "lost"
        return fight


app = FastAPI(title="Battle Service", description="Turn based fights against skeletons.")
battle = BattleService()


@app.post("/fights")
def start_fight(request: FightRequest) -> Fight:
    return battle.start(request)


@app.post("/fights/{fight_id}/turn")
def take_turn(fight_id: str, request: TurnRequest) -> Fight:
    try:
        return battle.turn(fight_id, request.action)
    except KeyError:
        raise HTTPException(404, "This fight does not exist any more")
    except FightOver:
        raise HTTPException(409, "This fight is already over")


@app.get("/health")
def health() -> dict:
    return {"service": "battle", "status": "UP"}
