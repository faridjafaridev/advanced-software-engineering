import asyncio

import httpx

from .client import ServiceClient, ServiceRefused


class Control:
    """Forwards start and stop requests to the launcher."""

    def __init__(self, client: ServiceClient):
        self.client = client
        self.url = client.registry.launcher

    async def switch(self, service: str, on: bool, by: str) -> dict:
        if service not in self.client.registry.services:
            raise ServiceRefused(404, f"There is no service called {service}")
        if not self.url:
            raise ServiceRefused(409, "Services can only be switched when the game runs with launcher.py")
        try:
            response = await self.client.http.post(
                f"{self.url}/services/{service}", json={"on": on, "by": by}, timeout=10
            )
            response.raise_for_status()
        except httpx.HTTPError:
            raise ServiceRefused(502, "The launcher did not answer")
        if on:
            await self.wait_until_up(service)
        return response.json()

    async def wait_until_up(self, service: str) -> None:
        for _ in range(120):
            if await self.client.is_up(service):
                return
            await asyncio.sleep(0.25)

    async def output(self, after: int) -> list[dict]:
        if not self.url:
            return []
        try:
            response = await self.client.http.get(f"{self.url}/output", params={"after": after})
            return response.json()
        except (httpx.HTTPError, ValueError):
            return []
