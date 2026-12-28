# Exercise 05 — Service-Oriented System with Two Independent Services

## Student Information

- **Full Name:** Amirhossein Ghassemzadeh
- **Student ID:** 405119241
- **Course:** Advanced Software Engineering
- **Instructor:** Majid Aboutalebi
- **Programming Languages:** Python 3 and Java (JDK 17 or later)

## Project: Manhattan K-Means (Version 3)

This version extends the Manhattan-distance K-Means project from Exercise 02
by introducing two independently running web services implemented in
different programming languages. The original clustering algorithm, terminal
results, and browser report are preserved.

## Architecture

| Service | Language | Endpoint | Responsibility |
| --- | --- | --- | --- |
| Data Validation | Java | `POST http://127.0.0.1:5001/validate` | Validate K, feature count, and numeric samples |
| Clustering | Python | `POST http://127.0.0.1:5000/cluster` | Perform K-Means using Manhattan distance |

The Python client orchestrates the two HTTP services. The Java service
accepts a plain-text request and returns validated data in JSON. The client
then sends that data to the Python Flask service using JSON. The local
result module formats and displays the returned clustering results.

Both web services run in separate processes on different ports. Each can
accept valid requests independently of the other. The Flask service retains
its original input checks for direct API requests.

## Running the Program

Requirements: Python 3, JDK 17 or later, Flask, and Requests. The Java
service uses the JDK's built-in HTTP server and requires no external Java
libraries.

From this submission directory:

```bash
cd Manhattan_KMeans_Web_V3
python -m pip install -r requirements.txt
```

Open three terminals in the project directory.

Terminal 1 — Java validation service:

```bash
java java_validation_service/DataValidationService.java
```

Terminal 2 — Python clustering service:

```bash
python -m services.app
```

Terminal 3 — Python client:

```bash
python main.py
```

After a successful run, open http://127.0.0.1:5000/ to view the calculation report.

## Tests

With both services running, execute the integration suite in the client
terminal:

```bash
python -m unittest discover -s tests -v
```

## Learning Objective

Demonstrate service independence, interoperability between Java and Python,
HTTP communication, validation at service boundaries, and orchestration of
independently deployed services.

For complete service contracts, setup instructions, and project details,
see the [project documentation](Manhattan_KMeans_Web_V3/README.md).
