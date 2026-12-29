"""Starts all services on a server. Stopped services restart after RESTART_AFTER seconds."""

import os
import signal
import threading

from launcher import Launcher


def main() -> None:
    # seconds before a service counts as offline
    os.environ.setdefault("HEALTH_TIMEOUT", "4")
    launcher = Launcher(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8000")),
        restart_after=int(os.getenv("RESTART_AFTER", "120")),
    )
    finished = threading.Event()
    for name in (signal.SIGTERM, signal.SIGINT):
        signal.signal(name, lambda *_: finished.set())
    launcher.start_all()
    finished.wait()
    launcher.stop_all()


if __name__ == "__main__":
    main()
