# National Code Validation REST API

**Student:** Amirhossein Ghassemzadeh  
**Student ID:** 405119241  
**Course:** Advanced Software Engineering  
**Instructor:** Majid Aboutalebi  
**Exercise 07:** Design a sample service and complete its documentation.  
**API version:** 1.0.0

## Project overview

This project exposes the reusable national code validation component from
Exercise 03 as an independently running REST-style HTTP service. Consumers
can use the service in any programming language that supports HTTP and JSON.
The original Python validation component and its tests are reused unchanged.

The service validates **format only**:

1. The input must be a string with exactly ten characters.
2. Every character must be an ASCII digit from 0 to 9.

Leading zeros are preserved. Spaces, letters, punctuation and non-ASCII
digits are rejected. This project does not implement a checksum, identity
verification or lookup in an official register.

## Architecture

```text
External Client
      |
      | POST /validations (HTTP + JSON)
      v
FastAPI Service (main.py)
      |
      | NationalCodeValidator.validate(code)
      v
Reusable Component (national_code_validator/validator.py)
      |
      | (is_valid, message)
      v
FastAPI Service
      |
      | HTTP 200 + JSON result
      v
External Client
```

The client interacts only with the public HTTP API. The service calls the
existing component internally, converts its returned tuple into a JSON
object, and sends the response. It does not need a database or user session.
Each request contains all the input necessary to complete the validation.

| File | Role |
| --- | --- |
| `main.py` | HTTP endpoints, request/response models and service startup |
| `national_code_validator/validator.py` | Original validation logic |
| `national_code_validator/__init__.py` | Public component interface |
| `example_client.py` | Independent HTTP consumer |
| `docs/API_REFERENCE.md` | Complete API reference and usage examples |
| `docs/openapi.json` | Exported OpenAPI service contract |
| `docs/TEST_CASES.md` | Test plan, expected outcomes and commands |
| `tests/test_validator.py` | Original component unit tests |
| `tests/test_api.py` | Real HTTP integration tests |

## Requirements and installation

- Python 3.10 or later (Python 3.12 recommended).
- FastAPI, Pydantic, Uvicorn and HTTPX.

Extract the project, open a terminal in its directory, and install the
dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the service

```bash
python main.py
```

The server listens locally at **http://127.0.0.1:8000**.
Keep this terminal open while using the API. Press Ctrl+C to stop the server.

If port 8000 is occupied, choose a different port:

```bash
python -m uvicorn main:app --host 127.0.0.1 --port 8001
```

Use the selected port in your browser and client. For the included example
client, update the API_URL variable when using a non-default port.

## Interactive documentation (Swagger / OpenAPI)

Open the following links after starting the service:

- [Swagger UI](http://127.0.0.1:8000/docs) — interactive endpoints, schemas,
  response examples and the **Try it out** feature.
- [ReDoc](http://127.0.0.1:8000/redoc) — alternative API reference.
- [OpenAPI JSON](http://127.0.0.1:8000/openapi.json) — live machine-readable
  contract.
- [Health check](http://127.0.0.1:8000/health) — server availability.

Swagger UI and ReDoc use external browser assets by default, so an internet
connection may be needed to display them. The service itself, this README,
the [API reference](docs/API_REFERENCE.md) and the bundled
[OpenAPI JSON](docs/openapi.json) do not require internet access after the
Python dependencies are installed.

## Try a validation in Swagger UI

1. Open http://127.0.0.1:8000/docs.
2. Expand `POST /validations`.
3. Select **Try it out**.
4. Enter the example JSON object:

```json
{"code": "0123456789"}
```

5. Select **Execute**. The expected HTTP status is 200:

```json
{
  "is_valid": true,
  "message": "National code format is valid."
}
```

Try an invalid format such as `{"code": "123456789A"}`.
The service returns HTTP 200 with `is_valid: false`, because it completed
the requested check. Missing or incorrectly typed JSON fields return
HTTP 422 instead.

Only fictional example values should be submitted.

## Run the separate client

With the service running, open a second terminal in the project directory:

```bash
python example_client.py
```

Enter a fictional string and view the result. The example client calls the
HTTP service; it never imports the component's implementation.

## Tests

Stop the normal service if desired, then run:

```bash
python -m unittest discover -s tests -v
```

The unit tests run the original component directly. The integration tests
automatically launch a temporary local HTTP server on an available port,
verify responses and documentation, and stop the server at the end. See the
[test plan](docs/TEST_CASES.md) for all scenarios.

## API documentation

| Method | Path | Purpose |
| --- | --- | --- |
| GET | /health | Check that the service is running |
| POST | /validations | Evaluate the format of a candidate national code |

For the complete request and response contract, status codes, examples,
error behavior, security limitations and integration instructions, see
[API_REFERENCE.md](docs/API_REFERENCE.md). The machine-readable OpenAPI
contract is provided in [openapi.json](docs/openapi.json).

## Scope and learning objective

This educational, local-only service demonstrates component reuse,
resource-oriented API design, stateless HTTP communication and service
documentation. No authentication, official identity verification or public
deployment is implemented. No submitted codes are written to files or
databases. A result of true means only that the two format rules passed,
not that the code exists, belongs to a person, or has a valid checksum.
