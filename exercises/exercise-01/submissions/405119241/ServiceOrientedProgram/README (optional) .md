# Service-Oriented Program

A minimal Python client and independent HTTP web service. The web service displays a default message, and the main program sends replacement text using a JSON POST request. Refresh the browser to view the new message.

## Architecture

`main.py` (client) -> HTTP POST /message -> `services/app.py` (Flask server)

Browser -> HTTP GET / -> HTML page showing the current message.

## Setup

From the project root, run:

```bash
python -m pip install -r requirements.txt
```

In terminal 1, run:

```bash
python -m services.app
```

Open http://127.0.0.1:5000/ in a web browser.

In terminal 2, run:

```bash
python main.py
```

Enter a non-empty message, then refresh the web page. Run the client again to send another message.

## API contract

- GET /: returns HTML showing the current message (HTTP 200).
- POST /message: accepts JSON such as `{"message": "Hello!"}` and returns `{"status": "success", "message": "Hello!"}` (HTTP 200). Invalid or missing messages return HTTP 400.

## Limitations

The message is stored in memory and resets when the server restarts. The service listens only on localhost, has no authentication, and uses Flask's development server. It is intended for a local educational demonstration, not production deployment.
