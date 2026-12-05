from fastapi import FastAPI
from scalar_fastapi import get_scalar_api_reference

app = FastAPI(title="Service 2")

@app.get("/message")
def get_message():
    return "Hello from Service 2"

@app.get("/scalar", include_in_schema=False)
def scalar_docs():
    return get_scalar_api_reference(
        openapi_url=app.openapi_url,
        title="Service 2 Documentation"
    )