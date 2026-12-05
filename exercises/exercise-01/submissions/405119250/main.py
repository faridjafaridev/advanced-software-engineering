from fastapi import FastAPI
from scalar_fastapi import get_scalar_api_reference
import httpx
import os

app = FastAPI(title="Service 1")

SERVICE2_URL = os.getenv(
    "SERVICE2_URL",
    "http://127.0.0.1:8002"
)

@app.get("/hello")
def say_hello():
    response = httpx.get(f"{SERVICE2_URL}/message")
    return response.json()

@app.get("/scalar", include_in_schema=False)
def scalar_docs():
    return get_scalar_api_reference(
        openapi_url=app.openapi_url,
        title="Service 1 Documentation"
    )