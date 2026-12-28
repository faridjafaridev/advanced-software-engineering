# Manhattan K-Means — Web Service Version 3

A service-oriented K-Means project with two independently running web
services implemented in different programming languages. The original
Manhattan-distance clustering algorithm, terminal output, and web report
from Version 2 are preserved.

## Architecture

```text
Python Client (main.py)
     |
     | POST /validate (HTTP, text request / JSON response)
     v
Java Data Validation Service (127.0.0.1:5001)
     |
     | Validated data returned to Client
     v
Python Client
     |
     | POST /cluster (HTTP, JSON)
     v
Python Flask Clustering Service (127.0.0.1:5000)
     |
     | Clustering result returned to Client
     v
Local Result Service (Python)
```

The client orchestrates both services. Neither web service calls the other.
Each can be started and called independently. The Flask service retains its
original input validation so that direct API calls remain safe.

## Requirements

- Python 3 (Python 3.12 recommended).
- JDK 17 or later, with `java` available in your terminal.
- Flask and Requests (the original Python dependencies).

The Java service uses the JDK's built-in HTTP server; no Maven, Spring Boot,
or external Java libraries are required.

## Run the Project

Open three terminals in the project directory.

Install the Python dependencies once:

```bash
python -m pip install -r requirements.txt
```

**Terminal 1 — Java validation service:**

```bash
java java_validation_service/DataValidationService.java
```

**Terminal 2 — Python clustering service:**

```bash
python -m services.app
```

**Terminal 3 — Python client:**

```bash
python main.py
```

Open http://127.0.0.1:5000/ in a browser and refresh after each successful
run to view the same calculation report provided by Version 2.

Set `RANDOM_SEED = 42` in `main.py` for repeatable results; `None`
preserves random initialization. The commented manual-input block is
optional; do not enable it alongside the hardcoded dataset.

## Service Contracts

### Java Validation Service

`POST http://127.0.0.1:5001/validate`

The request is UTF-8 plain text to keep the Java service dependency-free.
Line 1 contains K, line 2 contains the expected feature count, and each
subsequent line represents one sample with comma-separated numeric values.
No trailing newline is needed.

Example body:

```text
2
3
3,4,7
6,5,2
6,6,3
```

Successful response (HTTP 200):

```json
{"data": [[3,4,7],[6,5,2],[6,6,3]]}
```

The service rejects an empty dataset, an invalid K, samples with other than
three features, and nonnumeric or non-finite features. Values must be finite
when represented as Java doubles. Numeric tokens are preserved in the
response. Invalid requests return HTTP 400 and a JSON error message.

### Python Clustering Service

`POST http://127.0.0.1:5000/cluster`

The JSON request and response are unchanged from Version 2. A direct client
can submit valid JSON to this service even when Java is not running.

`GET http://127.0.0.1:5000/`

Displays the latest successful calculation report.

## Tests

With both web services running, open a third terminal and execute:

```bash
python -m unittest discover -s tests -v
```

The tests cover independent API calls, Java validation failures, orchestration
through both services, and the original browser report.

## Files

- `main.py`: client; sends validation to Java and clustering to Flask.
- `java_validation_service/DataValidationService.java`: standalone Java HTTP service.
- `services/data_service.py`: original Python validation, retained at the Flask boundary.
- `services/clustering_service.py`: unchanged Manhattan K-Means algorithm.
- `services/result_service.py`: unchanged result calculation and display.
- `services/app.py`: unchanged Flask API and report routes.
- `services/templates/report.html`: unchanged browser report.
- `requirements.txt`: unchanged Python dependencies.

The original limits still apply: empty clusters or nonconvergent runs return
an error rather than publishing an incomplete report. The Flask server
stores the latest successful report only in memory. Both servers are
intended for local development and bind to the loopback address.
