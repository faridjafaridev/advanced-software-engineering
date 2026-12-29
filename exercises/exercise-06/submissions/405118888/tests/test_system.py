"""Runs the real services on free ports and plays through the gateway."""

import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx
import pytest

ROOT = Path(__file__).parent.parent
NAMES = ["mining", "crafting", "battle", "score", "inventory", "shop", "gateway"]


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class System:
    def __init__(self, data_dir: Path):
        self.ports = {name: free_port() for name in NAMES}
        self.env = os.environ | {"DATA_DIR": str(data_dir)}
        self.env |= {f"{n.upper()}_URL": f"http://127.0.0.1:{p}" for n, p in self.ports.items()}
        self.running = {}
        self.http = httpx.Client(
            base_url=f"http://127.0.0.1:{self.ports['gateway']}", timeout=10, trust_env=False
        )

    def start(self, name: str) -> None:
        module = "gateway" if name == "gateway" else f"{name}_service"
        self.running[name] = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", f"services.{module}.main:app",
             "--port", str(self.ports[name]), "--log-level", "warning"],
            cwd=ROOT, env=self.env,
        )

    def wait_for(self, name: str) -> None:
        for _ in range(100):
            try:
                httpx.get(f"http://127.0.0.1:{self.ports[name]}/health", trust_env=False)
                return
            except httpx.HTTPError:
                time.sleep(0.1)
        raise TimeoutError(name)

    def stop(self, name: str) -> None:
        process = self.running.pop(name)
        process.terminate()
        process.wait()

    def post(self, path: str, **body) -> httpx.Response:
        return self.http.post(path, json=body)

    def state(self, player: str) -> dict:
        return self.http.get("/api/state", params={"player": player}).json()

    def give(self, player: str, **items) -> None:
        url = f"http://127.0.0.1:{self.ports['inventory']}/exchange"
        httpx.post(url, json={"player": player, "give": items}, trust_env=False).raise_for_status()


@pytest.fixture(scope="module")
def system(tmp_path_factory):
    system = System(tmp_path_factory.mktemp("data"))
    for name in NAMES:
        system.start(name)
    for name in NAMES:
        system.wait_for(name)
    yield system
    for name in list(system.running):
        system.stop(name)


def test_mining_fills_the_bag_and_gives_xp(system):
    result = system.post("/api/mine", player="miner").json()
    assert result["bag"]["items"] == result["ores"]
    assert result["score"]["xp"] > 0


def test_three_places_share_one_bag(system):
    system.give("trader", iron=20, coal=2)
    assert system.post("/api/craft", player="trader", recipe="Iron Sword").status_code == 200
    sold = system.post("/api/sell", player="trader").json()
    assert sold["bag"]["items"] == {"coins": 80}
    bought = system.post("/api/buy", player="trader", product="Iron Pickaxe").json()
    assert bought["bag"]["items"] == {"coins": 40}
    assert {t["name"] for t in bought["bag"]["tools"]} == {"Iron Sword", "Iron Pickaxe"}
    assert sum(system.post("/api/mine", player="trader").json()["ores"].values()) == 2


def test_refused_deals_cost_nothing(system):
    assert system.post("/api/craft", player="poor", recipe="Gold Sword").status_code == 409
    assert system.post("/api/buy", player="poor", product="Gold Pickaxe").status_code == 409
    assert system.post("/api/sell", player="poor").status_code == 409


def test_stopping_battle_only_closes_the_arena(system):
    system.stop("battle")
    try:
        places = system.state("miner")["places"]
        assert places == {"mine": True, "workshop": True, "shop": True, "arena": False}
        answer = system.post("/api/fights", player="miner")
        assert answer.status_code == 503
        assert answer.json()["offline"] == "battle"
        assert system.post("/api/mine", player="miner").status_code == 200
    finally:
        system.start("battle")
        system.wait_for("battle")
    assert system.state("miner")["places"]["arena"]


def test_xp_is_delivered_when_score_comes_back(system):
    system.stop("score")
    try:
        result = system.post("/api/mine", player="late")
        assert result.status_code == 200
        assert result.json()["score"] is None
        assert system.state("late")["waiting"] == 1
    finally:
        system.start("score")
        system.wait_for("score")
    state = system.state("late")
    assert state["waiting"] == 0
    assert state["score"]["xp"] > 0


def test_winning_pays_coins(system):
    for _ in range(30):
        fight = system.post("/api/fights", player="hero").json()
        while fight["status"] == "ongoing":
            result = system.post(f"/api/fights/{fight['id']}/turn", action="attack").json()
            fight = result["fight"]
        if fight["status"] == "won":
            assert result["bag"]["items"]["coins"] >= fight["monster"]["reward"]
            assert result["score"]["xp"] >= 50
            return
    pytest.fail("never won a fight")
