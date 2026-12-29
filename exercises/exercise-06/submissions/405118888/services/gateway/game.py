import asyncio
from urllib.parse import quote

from .client import ServiceClient, ServiceOffline, ServiceRefused

# services each place depends on
PLACES = {
    "mine": ["mining", "inventory"],
    "workshop": ["crafting", "inventory"],
    "shop": ["shop", "inventory"],
    "arena": ["battle"],
}


class Game:
    def __init__(self, client: ServiceClient):
        self.client = client
        self.waiting = []  # rewards for services that are offline
        self.lock = asyncio.Lock()

    async def state(self, player: str) -> dict:
        names = list(self.client.registry.services)
        up = dict(zip(names, await asyncio.gather(*(self.client.is_up(name) for name in names))))
        if any(up[service] for service, _, _ in self.waiting):
            await self.deliver_waiting()
        return {
            "services": up,
            "places": {place: all(up[s] for s in needs) for place, needs in PLACES.items()},
            "needs": PLACES,
            "bag": await self.bag(player, log=False) if up["inventory"] else None,
            "score": await self.score(player) if up["score"] else None,
            "waiting": len(self.waiting),
        }

    async def bag(self, player: str, log: bool = True) -> dict | None:
        try:
            return await self.client.get("inventory", f"/bag/{quote(player, safe='')}", log)
        except ServiceOffline:
            return None

    async def score(self, player: str) -> dict | None:
        try:
            return await self.client.get("score", f"/score/{quote(player, safe='')}", log=False)
        except ServiceOffline:
            return None

    async def mine(self, player: str) -> dict:
        bag = await self.client.get("inventory", f"/bag/{quote(player, safe='')}")
        found = await self.client.post(
            "mining", "/mine", {"player": player, "pickaxe_power": best(bag, "pickaxe", 0)}
        )
        bag = await self.client.post("inventory", "/exchange", {"player": player, "give": found["ores"]})
        score = await self.reward("score", "/score", {"player": player, "ores": found["ores"]})
        return {"ores": found["ores"], "bag": bag, "score": score}

    async def craft(self, player: str, recipe: str) -> dict:
        bag = await self.client.get("inventory", f"/bag/{quote(player, safe='')}")
        sword = await self.client.post("crafting", "/craft", {"recipe": recipe, "ores": bag["items"]})
        bag = await self.client.post("inventory", "/exchange", {
            "player": player,
            "take": sword["cost"],
            "tool": {"name": sword["name"], "kind": "sword", "power": sword["power"]},
        })
        score = await self.reward("score", "/score", {"player": player, "power": sword["power"]})
        return {"made": sword["name"], "bag": bag, "score": score}

    async def sell(self, player: str) -> dict:
        bag = await self.client.get("inventory", f"/bag/{quote(player, safe='')}")
        deal = await self.client.post("shop", "/sell", {"items": bag["items"]})
        if not deal["sold"]:
            raise ServiceRefused(409, "You have no ores to sell")
        bag = await self.client.post("inventory", "/exchange", {
            "player": player, "take": deal["sold"], "give": {"coins": deal["coins"]},
        })
        return {"coins": deal["coins"], "bag": bag}

    async def buy(self, player: str, product: str) -> dict:
        bag = await self.client.get("inventory", f"/bag/{quote(player, safe='')}")
        item = await self.client.post(
            "shop", "/buy", {"product": product, "coins": bag["items"].get("coins", 0)}
        )
        bag = await self.client.post("inventory", "/exchange", {
            "player": player,
            "take": {"coins": item["price"]},
            "tool": {"name": item["name"], "kind": item["kind"], "power": item["power"]},
        })
        return {"bought": item["name"], "bag": bag}

    async def start_fight(self, player: str) -> dict:
        # bag is None when inventory is offline
        bag = await self.bag(player)
        return await self.client.post("battle", "/fights", {
            "player": player,
            "sword_power": best(bag, "sword", 1),
            "shield_power": best(bag, "shield", 0),
        })

    async def fight_turn(self, fight_id: str, action: str) -> dict:
        fight = await self.client.post("battle", f"/fights/{quote(fight_id, safe='')}/turn", {"action": action})
        result = {"fight": fight, "bag": None, "score": None}
        if fight["status"] == "won":
            player = fight["player"]
            coins = {"coins": fight["monster"]["reward"]}
            result["bag"] = await self.reward("inventory", "/exchange", {"player": player, "give": coins})
            result["score"] = await self.reward("score", "/score", {"player": player, "won": True})
        return result

    async def reward(self, service: str, path: str, body: dict) -> dict | None:
        try:
            return await self.client.post(service, path, body)
        except ServiceOffline:
            self.waiting.append((service, path, body))
            return None

    async def deliver_waiting(self) -> None:
        async with self.lock:
            todo, self.waiting = self.waiting, []
            for service, path, body in todo:
                await self.reward(service, path, body)


def best(bag: dict | None, kind: str, default: int) -> int:
    tools = bag["tools"] if bag else []
    return max((t["power"] for t in tools if t["kind"] == kind), default=default)
