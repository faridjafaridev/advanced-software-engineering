import subprocess
import sys
import time

import httpx
import pytest

from launcher import SERVICES, Launcher
from tests.test_system import ROOT, free_port


@pytest.fixture
def launcher():
    launcher = Launcher(port=free_port(), restart_after=2)
    launcher.ports |= {name: free_port() for name in SERVICES}
    launcher.control_port = free_port()
    with pytest.MonkeyPatch.context() as env:
        for name in SERVICES:
            env.setenv(f"{name.upper()}_URL", f"http://127.0.0.1:{launcher.ports[name]}")
        launcher.start_all()
        yield launcher
        launcher.stop_all()


def wait(check):
    for _ in range(100):
        try:
            if check():
                return
        except httpx.HTTPError:
            pass
        time.sleep(0.1)
    raise TimeoutError


def test_switching_a_service_from_the_game(launcher):
    url = f"http://127.0.0.1:{launcher.ports['gateway']}"
    with httpx.Client(base_url=url, timeout=15, trust_env=False) as http:
        def battle_is_up():
            return http.get("/api/state", params={"player": "Ali"}).json()["services"]["battle"]

        wait(battle_is_up)
        old = launcher.running["battle"]
        answer = http.post("/api/services/battle", json={"player": "Ali", "on": False})
        assert answer.json() == {"service": "battle", "on": False, "changed": True}
        assert old.poll() is not None
        assert not battle_is_up()

        texts = [line["text"] for line in http.get("/api/log").json()["output"] if line["service"] == "battle"]
        assert any(text.startswith("stopped by Ali") for text in texts)

        wait(battle_is_up)
        assert launcher.running["battle"].pid != old.pid

        assert http.post("/api/services/gateway", json={"player": "Ali", "on": False}).status_code == 404


def test_run_local_quits_cleanly():
    result = subprocess.run(
        [sys.executable, "-c", "import run_local, launcher; launcher.Launcher.start_all = lambda self: None; run_local.main()"],
        cwd=ROOT, input="status\nstop battle\nquit\n", capture_output=True, text=True, timeout=30,
    )
    assert result.returncode == 0
    assert "nothing to do" in result.stdout
