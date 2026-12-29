import os


class ServiceRegistry:
    """Service addresses. Can be overridden with e.g. BATTLE_URL."""

    # localhost tries IPv6 first on Windows, which delays every call
    DEFAULTS = {
        "mining": "http://127.0.0.1:8001",
        "crafting": "http://127.0.0.1:8002",
        "battle": "http://127.0.0.1:8003",
        "score": "http://127.0.0.1:8004",
        "inventory": "http://127.0.0.1:8005",
        "shop": "http://127.0.0.1:8006",
    }

    def __init__(self):
        self.services = {
            name: os.getenv(f"{name.upper()}_URL", url).rstrip("/") for name, url in self.DEFAULTS.items()
        }
        # set by launcher.py
        self.launcher = os.getenv("LAUNCHER_URL", "")

    def url_of(self, name: str) -> str:
        return self.services[name]
