from urllib.error import HTTPError
from urllib.request import Request, urlopen


def call(title, url, method="GET"):
    try:
        with urlopen(Request(url, method=method), timeout=10) as res:
            print(f"{title}: {res.status} {res.read().decode()}")
    except HTTPError as e:
        print(f"{title}: {e.code} {e.read().decode()}")


ORDERS = "http://127.0.0.1:8002/orders"
call("1) Products      ", "http://127.0.0.1:8001/products")
call("2) New order     ", ORDERS + "?product_id=1&quantity=2", "POST")
call("3) Over-order    ", ORDERS + "?product_id=1&quantity=100", "POST")
call("4) Unknown item  ", ORDERS + "?product_id=99&quantity=1", "POST")
call("5) Orders list   ", ORDERS)
call("6) Stock updated ", "http://127.0.0.1:8001/products/1")
