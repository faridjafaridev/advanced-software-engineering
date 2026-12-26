
import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


PRODUCTS = "http://127.0.0.1:8001/products"
ORDERS = "http://127.0.0.1:8002/orders"
PAYMENTS = "http://127.0.0.1:8003/payments"


def call(title, url, method="GET"):

    try:
        request = Request(url, method=method)

        with urlopen(request, timeout=10) as response:
            body = response.read().decode()

            print(f"\n{title}")
            print(f"Status: {response.status}")
            print(json.dumps(
                json.loads(body),
                indent=4
            ))

    except HTTPError as e:

        body = e.read().decode()

        print(f"\n{title}")
        print(f"Status: {e.code}")

        try:
            print(json.dumps(json.loads(body), indent=4))
        except json.JSONDecodeError:
            print(body)

    except URLError as e:
        print(f"\n{title}: Service unavailable - {e}")


# 1. List products
call("1) Product list", PRODUCTS)


# 2. Successful order and payment
success_params = urlencode({
    "product_id": 1,
    "quantity": 2
})

call(
    "2) Successful order",
    ORDERS + "?" + success_params,
    "POST"
)


# 3. Failed payment
failure_params = urlencode({
    "product_id": 1,
    "quantity": 1,
    "simulate_failure": "true"
})

call(
    "3) Failed payment",
    ORDERS + "?" + failure_params,
    "POST"
)


# 4. Over-order
over_order_params = urlencode({
    "product_id": 1,
    "quantity": 100
})

call(
    "4) Over-order",
    ORDERS + "?" + over_order_params,
    "POST"
)


# 5. Final product stock
call(
    "5) Product stock after orders",
    PRODUCTS + "/1"
)


# 6. All orders
call(
    "6) All orders",
    ORDERS
)


# 7. All payments
call(
    "7) All payments",
    PAYMENTS
)
