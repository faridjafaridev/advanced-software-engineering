"""HTTP calls between services."""

from typing import Any

import httpx

SERVICE_URLS = {
    "user": "http://localhost:8001",
    "product": "http://localhost:8002",
    "order": "http://localhost:8003",
    "inventory": "http://localhost:8004",
    "notification": "http://localhost:8005",
}


class ServiceError(Exception):
    def __init__(self, service: str, message: str, status_code: int = 500):
        self.service = service
        self.message = message
        self.status_code = status_code
        super().__init__(f"{service}: {message}")


async def call_service(
    service_name: str,
    endpoint: str,
    method: str = "GET",
    data: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
    timeout: int = 30,
) -> dict[str, Any] | None:
    if service_name not in SERVICE_URLS:
        raise ServiceError("gateway", f"Unknown service: {service_name}")

    url = f"{SERVICE_URLS[service_name]}{endpoint}"
    request_headers = headers or {}

    async with httpx.AsyncClient(timeout=timeout) as client:
        try:
            if method.upper() == "GET":
                response = await client.get(url, headers=request_headers)
            elif method.upper() == "POST":
                response = await client.post(url, json=data, headers=request_headers)
            elif method.upper() == "PUT":
                response = await client.put(url, json=data, headers=request_headers)
            elif method.upper() == "DELETE":
                response = await client.delete(url, headers=request_headers)
            else:
                raise ServiceError("gateway", f"Unsupported method: {method}")

            if response.status_code >= 400:
                raise ServiceError(
                    service_name,
                    f"Service returned {response.status_code}",
                    response.status_code,
                )

            return response.json()
        except httpx.RequestError as e:
            raise ServiceError(service_name, str(e)) from e


__all__ = ["call_service", "SERVICE_URLS", "ServiceError"]
