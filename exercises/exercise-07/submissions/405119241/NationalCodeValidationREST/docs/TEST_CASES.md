# Test Plan — National Code Validation API

## Test objective

Verify that the original component still applies only the two required
format checks and that the REST API follows its documented HTTP/JSON
contract. All test inputs are fictional and are not identity records.

## Test matrix

| Scenario | Example / request | Expected |
| --- | --- | --- |
| Ten ASCII digits | "1234567890" | 200, true |
| Leading zero | "0123456789" | 200, true |
| Nine digits | "123456789" | 200, false; length message |
| Eleven digits | "12345678901" | 200, false; length message |
| Empty string | "" | 200, false; length message |
| Letter | "123456789A" | 200, false; character message |
| Punctuation | "123456789-" | 200, false; character message |
| Space | "123456789 " | 200, false; character message |
| Persian and Arabic-Indic digits | "۱۲۳۴۵۶۷۸۹۰", "١٢٣٤٥٦٧٨٩٠" | 200, false; character message |
| Repeated digits | "0000000000" | 200, true; format only |
| Numeric code | {"code": 1234567890} | 422, JSON error |
| Null, boolean or list field | {"code": null}, etc. | 422, JSON error |
| Missing field | {} | 422, JSON error |
| Extra field | {"code": "0123456789", "extra": 1} | 422, JSON error |
| Body is an array | ["0123456789"] | 422, JSON error |
| Malformed JSON or missing body | Invalid or absent payload | 422, JSON error |
| Health check | GET /health | 200, {"status": "ok"} |
| Wrong HTTP method | GET /validations | 405 |
| Swagger and ReDoc endpoints | GET /docs, GET /redoc | 200, HTML |
| OpenAPI contract | GET /openapi.json | 200; documented operations and schemas present |

For string scenarios, send the value as the `code` field of a JSON object.

## Automated tests

Install the dependencies and execute:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

The ten original unit tests are copied from Exercise 03.
Eleven API integration tests send actual HTTP requests to a Uvicorn server
started on a temporary local port. Several tests use subtests for multiple
candidate values. The test server is stopped automatically.

## Manual test through Swagger UI

1. Start `python main.py`.
2. Open http://127.0.0.1:8000/docs.
3. Expand POST /validations and use Try it out.
4. Enter `{"code": "0123456789"}`, execute and check HTTP 200 and true.
5. Enter `{"code": "123456789A"}`, execute and check HTTP 200 and false.
6. Send a numeric code (without quotes) from a client or PowerShell and
   verify HTTP 422.
7. Open /health and verify the status is "ok".
8. Open /openapi.json and verify that the request and response schemas
   match the API reference.

If Swagger UI cannot load its remote browser assets, use PowerShell or
the supplied Python client and read the offline documentation.

## Acceptance criteria

All component and integration tests must pass. Valid and invalid
strings return the documented result without changing the original
component's rules. Malformed requests are clearly distinguished from
format failures. The live OpenAPI contract and bundled JSON describe
the public endpoints and responses.
