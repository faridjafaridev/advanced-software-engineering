# Exercise 07 — Sample REST Service and Documentation

## Student Information

- **Full Name:** Amirhossein Ghassemzadeh
- **Student ID:** 405119241
- **Course:** Advanced Software Engineering
- **Instructor:** Majid Aboutalebi
- **Programming Language:** Python 3 (3.10 or later)

## Project Overview

This project exposes the national code validation component developed in
Exercise 03 as an independent REST-style web service. The existing component
and its original unit tests are reused without modification.

The service checks whether a string consists of exactly ten ASCII digits
(0–9). Leading zeros are preserved. It validates format only, not the
checksum, official registration or ownership of an identity.

## Architecture and Reusability

```text
External Client
      |
      | POST /validations (HTTP + JSON)
      v
FastAPI Service
      |
      | NationalCodeValidator.validate(code)
      v
Original Validation Component (Exercise 03)
      |
      v
JSON Validation Result
```

Unlike Exercise 03, where another program reuses the component through its
Python interface, this exercise allows a consumer to reuse the service
through HTTP without importing Python code. A client can therefore be written
in a different programming language. The service is stateless and does not
store submitted codes.

## API and Service Documentation

FastAPI generates interactive Swagger UI documentation and a machine-readable
OpenAPI contract. The documentation does not create reusability by itself;
the HTTP interface enables reuse, while the documentation explains how an
independent consumer can use that interface correctly.

| API feature | Purpose for the consumer |
| --- | --- |
| `POST /validations` | Specifies the method and resource used to submit a validation request |
| `GET /health` | Provides an optional availability check before calling the service |
| `ValidationRequest` schema | Defines the required string input and its JSON structure |
| `ValidationResult` schema | Defines the boolean result and explanatory message |
| `ErrorResponse` schema | Documents the structure of invalid-request errors |
| `HealthResponse` schema | Defines the health-check response |

The Schemas section is intentionally retained in Swagger because it documents
the public data contract. The health endpoint is a supporting operation; it
is not part of the national code validation logic. A consumer does not need
to view Swagger or use the health endpoint to invoke the validation service.

A valid HTTP request returns status 200 and a JSON validation result, even
when the candidate fails a format rule. An invalid JSON request (for example,
a numeric code instead of a string) returns 422 and an error message.
The API does not expose the submitted code in its responses.

## Running the Service

From this submission directory:

```bash
cd NationalCodeValidationREST
python -m pip install -r requirements.txt
python main.py
```

The service runs at http://127.0.0.1:8000.

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- OpenAPI JSON: http://127.0.0.1:8000/openapi.json

The interactive documentation may need an internet connection to load its
browser assets. The service and included Markdown/OpenAPI documentation work
locally after installing the Python dependencies.

To test a separate consumer, open another terminal in the project directory:

```bash
python example_client.py
```

## Tests

```bash
python -m unittest discover -s tests -v
```

The suite includes ten original component unit tests and eleven real HTTP
integration tests. All 21 tests passed during development. The integration
tests launch a temporary local server, verify requests, responses and API
documentation, and stop the server automatically.

## Complete Documentation

- [Project guide](NationalCodeValidationREST/README.md)
- [API reference](NationalCodeValidationREST/docs/API_REFERENCE.md)
- [OpenAPI contract](NationalCodeValidationREST/docs/openapi.json)
- [Test plan](NationalCodeValidationREST/docs/TEST_CASES.md)

## Learning Objective

Demonstrate the reuse of an existing component through a standalone,
language-independent service and provide a clear, complete public service
contract so other applications can integrate with it.
