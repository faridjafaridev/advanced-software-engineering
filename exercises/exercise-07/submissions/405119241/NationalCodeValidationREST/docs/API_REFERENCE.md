# API Reference — National Code Validation

## 1. Service information

| Property | Value |
| --- | --- |
| API name | National Code Validation API |
| Version | 1.0.0 |
| Base URL (local) | http://127.0.0.1:8000 |
| Protocol | HTTP |
| Data format | JSON (UTF-8) |
| Authentication | None; local educational service |
| Storage | None |
| Contract | OpenAPI, exported as [openapi.json](openapi.json) |

The API checks the format of an Iranian national code. It intentionally does
not verify the check digit, official registration or ownership of an identity.
The implementation calls the unchanged Exercise 03 component.

The application uses a stateless request/response model: every validation
contains its own input, and no server-side session is required. The
`/validations` path represents validation operations; POST processes the
submitted representation. Validation results are not persistent resources,
so there is no record ID or subsequent GET, PUT or DELETE for a validation.

## 2. Health endpoint

`GET /health`

No parameters, request body or authentication are required.

**Success — HTTP 200**

```json
{"status": "ok"}
```

This means the local API responds; it is not an external identity-provider
health check.

## 3. Validation endpoint

`POST /validations`

### Request

Header: `Content-Type: application/json`

No path or query parameters are required.

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| code | string | Yes | Candidate code, including any leading zero |

The JSON body must be an object containing exactly the `code` field.
Numbers, null, booleans, arrays and extra fields are invalid requests.
No string is trimmed or converted to a number.

**Example**

```json
{"code": "0123456789"}
```

The request schema accepts any string, including a short or non-digit string.
The component evaluates the two format rules and returns an explicit result.
This allows invalid candidates to receive useful validation messages instead
of being rejected before the component is called.

### Response — HTTP 200

| Field | Type | Description |
| --- | --- | --- |
| is_valid | boolean | True when both format rules pass; false otherwise |
| message | string | Explanation of the outcome |

**Valid format**

```json
{
  "is_valid": true,
  "message": "National code format is valid."
}
```

**Incorrect length**

Request: `{"code": "123456789"}`

```json
{
  "is_valid": false,
  "message": "National code must contain exactly 10 characters."
}
```

**Invalid characters**

Request: `{"code": "123456789A"}`

```json
{
  "is_valid": false,
  "message": "National code must contain only digits from 0 to 9."
}
```

If both rules fail, the component reports the length error first, as in
Exercise 03. Repeated digits are intentionally accepted if both format rules
pass. For example, ten zeros satisfy this format-only specification.

### Response — HTTP 422

The request cannot be interpreted according to the API contract.
Examples include malformed JSON, missing fields, extra fields, a numeric
code or a body that is not an object.

Request: `{"code": 1234567890}`

```json
{
  "error": "Send a JSON object containing only the string field \"code\"."
}
```

The candidate is not echoed in this error response.

### Other HTTP statuses

| Status | Meaning | Consumer action |
| --- | --- | --- |
| 200 OK | Validation completed or health check succeeded | Read the JSON result; check is_valid for validation |
| 422 Unprocessable Content | Invalid request body | Correct the JSON structure and types |
| 404 Not Found | Unsupported route | Check the URL |
| 405 Method Not Allowed | Wrong HTTP method for a route | Use the documented method |
| 500 Internal Server Error | Unexpected server failure | Inspect local server logs |

404 and 405 use FastAPI's standard JSON detail response. Unexpected 500
responses are framework errors and are outside the validation result schema.
If the service cannot be contacted, no HTTP status or validation result is
available; handle the network error locally.

## 4. Example requests from other clients

Start the service before sending these requests.

### PowerShell (Windows)

```powershell
$body = @{ code = "0123456789" } | ConvertTo-Json
Invoke-RestMethod -Method Post `
    -Uri "http://127.0.0.1:8000/validations" `
    -ContentType "application/json" -Body $body
```

### curl (Linux, macOS or Git Bash)

```bash
curl -X POST http://127.0.0.1:8000/validations \
  -H 'Content-Type: application/json' \
  -d '{"code":"0123456789"}'
```

### Python

```python
import httpx

response = httpx.post(
    "http://127.0.0.1:8000/validations",
    json={"code": "0123456789"},
    timeout=5,
)
response.raise_for_status()
result = response.json()
print(result["is_valid"], result["message"])
```

Use strings even for codes that contain only digits. An integer can lose
leading zeros and does not satisfy the request contract.

## 5. Interactive and machine-readable documentation

- `GET /docs` — Swagger UI (interactive documentation).
- `GET /redoc` — ReDoc reference.
- `GET /openapi.json` — current OpenAPI contract generated by FastAPI.
- `GET /` — redirects to Swagger UI.

The exported contract is bundled in [openapi.json](openapi.json). It
includes schemas, operations, examples and documented responses.
To regenerate it after a contract or dependency change, run this command
from the project directory:

```bash
python -c "import json; from pathlib import Path; from main import app; Path('docs/openapi.json').write_text(json.dumps(app.openapi(), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')"
```

The interactive pages may need internet access to download their display
assets. You can still use the local API, the exported JSON and this reference
without those assets.

## 6. Security, privacy and limitations

- The default server binds to loopback (127.0.0.1), not the public internet.
- This is a local educational demo; it has no login, API key, HTTPS, rate
  limit or production deployment configuration.
- Requests use a JSON body instead of putting the candidate into a URL or
  query string. The application contains no database, persistent request
  recording or code-body logging.
- The API does not include submitted codes in its validation results or
  request-contract errors. Default server access logs record request
  metadata such as method, path and status, not the body.
- Do not submit actual identity data for this exercise. If deployed beyond
  localhost, use appropriate transport security, authorization, privacy
  controls and operational safeguards.
- A valid result is a statement about string format only. It must not be used
  as evidence of a person's identity or official code validity.

## 7. Compatibility and maintenance

The public contract is versioned as 1.0.0 in the OpenAPI metadata.
Consumers depend on HTTP methods, paths, field names, field types and
the documented statuses, not internal Python class names.
The API implementation and standalone component can be maintained
separately as long as the documented contract is preserved.
