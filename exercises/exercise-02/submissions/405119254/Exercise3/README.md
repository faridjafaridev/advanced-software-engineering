# Exercise 3 - Service-Oriented Application (SOA)

## Overview
This example contains two independently running services implemented in different programming languages:

1. **Product Service (Python + FastAPI)** - owns product information and exposes product details over HTTP/JSON.
2. **Order Service (JavaScript + Node.js + Express)** - accepts orders and calls the Product Service to retrieve product information.

The services communicate through REST-style HTTP requests. The Order Service does not directly access the Product Service's internal data.

## Requirements
- Python 3.10 or newer
- Node.js 18 or newer (the built-in `fetch` API is used)

## 1. Start Product Service
Open a terminal in `Exercise3/product_service`:

```bash
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000
```

It will run at `http://127.0.0.1:8000`.
Interactive API documentation: `http://127.0.0.1:8000/docs`.

## 2. Start Order Service
Open a second terminal in `Exercise3/order_service`:

```bash
npm install
npm start
```

It will run at `http://127.0.0.1:3000`.

## 3. Test the interaction
With both services running, send this request using the terminal:

```bash
curl -X POST http://127.0.0.1:3000/orders ^
  -H "Content-Type: application/json" ^
  -d "{\"product_id\":1,\"quantity\":2}"
```

On Windows PowerShell, if the multi-line command is inconvenient, use one line:

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:3000/orders -ContentType "application/json" -Body '{"product_id":1,"quantity":2}'
```

Expected result includes:
- `product_name`: `Keyboard`
- `quantity`: `2`
- `total_price`: `1500000`
- `status`: `accepted`

You can also open `http://127.0.0.1:3000/orders` to view orders created during the current run.

## Architecture and independence
- Each service has its own process, source code, runtime, and HTTP endpoint.
- Product Service is written in Python; Order Service is written in JavaScript.
- The services exchange JSON over HTTP.
- Start Product Service first, then Order Service. If Product Service is unavailable, Order Service reports a connection error.

## Scope
This is a small educational demonstration. Product data and orders are held in memory, so they reset when the relevant service restarts. The example demonstrates service separation and communication, not a production-ready payment or inventory system.
