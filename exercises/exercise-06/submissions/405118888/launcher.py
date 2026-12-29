import os
import subprocess
import sys
import threading
import time
from collections import deque

import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

ROOT = os.path.dirname(os.path.abspath(__file__))
SERVICES = ["mining", "crafting", "battle", "score", "inventory", "shop"]


class Launcher:
    """Runs every service in its own process and keeps what they print."""

    def __init__(self, host: str = "127.0.0.1", port: int = 8000, restart_after: int | None = None):
        self.host = host
        self.ports = {"gateway": port} | {name: 8001 + i for i, name in enumerate(SERVICES)}
        self.control_port = 8010
        self.restart_after = restart_after
        self.running = {}
        self.readers = {}
        self.timers = {}
        self.output = deque(maxlen=200)
        self.last_id = 0
        self.lock = threading.RLock()
        self.output_lock = threading.Lock()

    def is_running(self, name: str) -> bool:
        return name in self.running and self.running[name].poll() is None

    def start(self, name: str, by: str = "terminal") -> bool:
        with self.lock:
            if self.is_running(name):
                return False
            if name in self.timers:
                self.timers.pop(name).cancel()
            module = "gateway" if name == "gateway" else f"{name}_service"
            process = subprocess.Popen(
                [sys.executable, "-m", "uvicorn", f"services.{module}.main:app",
                 "--host", self.host if name == "gateway" else "127.0.0.1",
                 "--port", str(self.ports[name]), "--no-access-log", "--no-use-colors"],
                cwd=ROOT,
                env=os.environ | {"LAUNCHER_URL": f"http://127.0.0.1:{self.control_port}"},
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            self.running[name] = process
            self.log(name, f"started by {by}, process {process.pid}, port {self.ports[name]}")
            self.readers[name] = threading.Thread(target=self._read, args=(name, process), daemon=True)
            self.readers[name].start()
            return True

    def stop(self, name: str, by: str = "terminal") -> bool:
        with self.lock:
            if not self.is_running(name):
                return False
            process = self.running.pop(name)
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
            self.readers[name].join(timeout=1)
            self.log(name, f"stopped by {by}, process {process.pid} is gone")
            if self.restart_after:
                timer = threading.Timer(self.restart_after, self.start, (name, "the timer"))
                timer.daemon = True
                self.timers[name] = timer
                timer.start()
                self.log(name, f"will start again by itself in {self.restart_after} seconds")
            return True

    def start_all(self) -> None:
        threading.Thread(target=self._serve_control, daemon=True).start()
        for name in self.ports:
            self.start(name)

    def stop_all(self) -> None:
        self.restart_after = None
        with self.lock:
            for timer in self.timers.values():
                timer.cancel()
            for name in list(self.running):
                self.stop(name)

    def log(self, service: str, text: str) -> None:
        with self.output_lock:
            self.last_id += 1
            self.output.append({"id": self.last_id, "time": time.time(), "service": service, "text": text})

    def lines_after(self, last_id: int) -> list[dict]:
        with self.output_lock:
            return [line for line in self.output if line["id"] > last_id]

    def _read(self, name: str, process: subprocess.Popen) -> None:
        for line in process.stdout:
            line = line.strip().removesuffix(" (Press CTRL+C to quit)")
            if not line or "Waiting for application" in line:
                continue
            self.log(name, line)
            # normal messages only go to the game panel, problems also to the terminal
            if not line.startswith("INFO"):
                print(f"[{name}] {line}")

    def _serve_control(self) -> None:
        uvicorn.run(control_app(self), host="127.0.0.1", port=self.control_port, log_level="warning")


class Switch(BaseModel):
    on: bool
    by: str


def control_app(launcher: Launcher) -> FastAPI:
    """Lets the gateway switch services. Only reachable from this computer."""
    app = FastAPI(title="Launcher")

    @app.post("/services/{name}")
    def switch(name: str, request: Switch) -> dict:
        if name not in SERVICES:
            raise HTTPException(404, f"There is no service called {name}")
        changed = launcher.start(name, request.by) if request.on else launcher.stop(name, request.by)
        return {"service": name, "on": request.on, "changed": changed}

    @app.get("/output")
    def output(after: int = 0) -> list[dict]:
        return launcher.lines_after(after)

    return app
