import pytest

from services.battle_service.main import BattleService, FightOver, FightRequest
from services.crafting_service.main import CraftingService
from services.inventory_service.main import (
    AlreadyOwned, ExchangeRequest, InventoryService, NotEnough, Tool,
)
from services.mining_service.main import MiningService
from services.score_service.main import ScoreRequest, ScoreService
from services.shop_service.main import ShopService


@pytest.fixture
def inventory(tmp_path):
    return InventoryService(tmp_path / "inventory.db")


def test_better_pickaxe_gives_more_ores():
    assert sum(MiningService().mine("Ali", 0).ores.values()) == 1
    assert sum(MiningService().mine("Ali", 2).ores.values()) == 3


def test_crafting_checks_the_cost():
    crafting = CraftingService()
    cost = crafting.find("Iron Sword").cost
    assert crafting.can_afford({"iron": 4, "coal": 2}, cost)
    assert not crafting.can_afford({"iron": 4}, cost)


def test_shop_only_buys_ores():
    offer = ShopService().offer({"iron": 2, "coins": 50})
    assert offer.sold == {"iron": 2}
    assert offer.coins == 10


def test_inventory_exchange(inventory):
    inventory.exchange(ExchangeRequest(player="Ali", give={"iron": 3}))
    bag = inventory.exchange(ExchangeRequest(player="Ali", take={"iron": 1}, give={"coins": 5}))
    assert bag.items == {"iron": 2, "coins": 5}
    assert inventory.bag("Sara").items == {}


def test_failed_exchange_changes_nothing(inventory):
    sword = Tool(name="Iron Sword", kind="sword", power=6)
    inventory.exchange(ExchangeRequest(player="Ali", give={"iron": 8}, tool=sword))
    with pytest.raises(NotEnough):
        inventory.exchange(ExchangeRequest(player="Ali", take={"iron": 4, "coal": 2}))
    with pytest.raises(AlreadyOwned):
        inventory.exchange(ExchangeRequest(player="Ali", take={"iron": 4}, tool=sword))
    assert inventory.bag("Ali").items == {"iron": 8}


def test_inventory_survives_a_restart(tmp_path):
    path = tmp_path / "inventory.db"
    InventoryService(path).exchange(ExchangeRequest(player="Ali", give={"gold": 1}))
    assert InventoryService(path).bag("Ali").items == {"gold": 1}


def test_score_adds_up(tmp_path):
    score = ScoreService(tmp_path / "score.db")
    score.add(ScoreRequest(player="Ali", ores={"diamond": 3}))
    total = score.add(ScoreRequest(player="Ali", won=True))
    assert total.xp == 110
    assert total.rank == "Iron Adventurer"


def test_fight_ends_and_cannot_continue():
    battle = BattleService()
    fight = battle.start(FightRequest(player="Ali", sword_power=11, shield_power=2))
    while fight.status == "ongoing":
        fight = battle.turn(fight.id, "attack")
    assert fight.hero_hp == 0 or fight.monster_hp == 0
    with pytest.raises(FightOver):
        battle.turn(fight.id, "attack")
