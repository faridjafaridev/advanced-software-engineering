import os
import time
from collections import deque

import httpx

from .registry import ServiceRegistry


class ServiceOffline(Exception):
    def __init__(self, service: str):
        super().__init__(f"The {service} service is offline")
        self.service = service


class ServiceRefused(Exception):
    """The service answered with a 4xx error, e.g. not enough ores."""

    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status


class ServiceClient:
    def __init__(self, registry: ServiceRegistry, timeout: float = 3.0):
        self.registry = registry
        self.http = httpx.AsyncClient(timeout=timeout, trust_env=False)
        self.health_timeout = float(os.getenv("HEALTH_TIMEOUT", "1"))
        self.calls = deque(maxlen=100)
        self.last_id = 0

    async def get(self, service: str, path: str, log: bool = True):
        return await self._send("GET", service, path, None, log)

    async def post(self, service: str, path: str, body: dict):
        return await self._send("POST", service, path, body, True)

    async def _send(self, method: str, service: str, path: str, body: dict | None, log: bool):
        start = time.perf_counter()
        status = "OFFLINE"
        try:
            response = await self.http.request(method, self.registry.url_of(service) + path, json=body)
            if response.status_code >= 500:
                raise ServiceOffline(service)
            if response.status_code >= 400:
                status = "REFUSED"
                detail = response.json().get("detail")
                raise ServiceRefused(response.status_code, detail if isinstance(detail, str) else "Bad request")
            status = "OK"
            return response.json()
        except (httpx.HTTPError, ValueError):
            status = "OFFLINE"
            raise ServiceOffline(service)
        finally:
            if log:
                self._log(service, f"{method} {path}", status, start)

    async def is_up(self, service: str) -> bool:
        try:
            response = await self.http.get(self.registry.url_of(service) + "/health", timeout=self.health_timeout)
            return response.status_code == 200
        except httpx.HTTPError:
            return False

    def _log(self, service: str, call: str, status: str, start: float) -> None:
        self.last_id += 1
        ms = round((time.perf_counter() - start) * 1000)
        self.calls.append({
            "id": self.last_id, "time": time.time(), "service": service, "call": call, "status": status, "ms": ms,
        })
