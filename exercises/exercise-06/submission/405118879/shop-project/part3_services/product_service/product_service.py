
import json
import sys
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[2] / "part1_component")
)

from inventory import InventoryComponent, Product  # noqa: E402


HOST = "127.0.0.1"
PORT = 8001

inventory = InventoryComponent()

inventory.add_product(Product(1, "Laptop", 45000000, 5))
inventory.add_product(Product(2, "Mouse", 500000, 20))
inventory.add_product(Product(3, "Keyboard", 900000, 10))


class ProductHandler(BaseHTTPRequestHandler):

    def reply(self, status, data):
        body = json.dumps(data).encode("utf-8")

        self.send_response(status)
        self.send_header(
            "Content-Type",
            "application/json; charset=utf-8"
        )
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()

        self.wfile.write(body)

    def find(self, text):
        return (
            inventory.find_by_id(int(text))
            if text.isdecimal()
            else None
        )

    def do_GET(self):
        parts = urlparse(self.path).path.strip("/").split("/")

        if parts == ["products"]:
            return self.reply(
                200,
                [asdict(p) for p in inventory.get_all()]
            )

        if len(parts) == 2 and parts[0] == "products":
            product = self.find(parts[1])

            if product:
                return self.reply(200, asdict(product))

        return self.reply(404, {"error": "Product not found"})

    def do_POST(self):
        url = urlparse(self.path)
        parts = url.path.strip("/").split("/")

        # POST /products/{id}/reserve
        if (
            len(parts) == 3
            and parts[0] == "products"
            and parts[2] == "reserve"
        ):
            product = self.find(parts[1])

            if product is None:
                return self.reply(404, {"error": "Product not found"})

            params = parse_qs(url.query)

            try:
                quantity = int(params["quantity"][0])
                reservation_id = params["reservation_id"][0]
            except (KeyError, ValueError, IndexError):
                return self.reply(400, {"error": "Invalid reservation data"})

            if quantity <= 0 or not reservation_id:
                return self.reply(400, {"error": "Invalid reservation data"})

            success = inventory.reserve(
                product.id,
                quantity,
                reservation_id
            )

            if not success:
                return self.reply(
                    409,
                    {"error": "Reservation failed"}
                )

            return self.reply(
                200,
                {
                    "message": "Product reserved successfully",
                    "reservation_id": reservation_id,
                    "product": asdict(product),
                    "quantity": quantity
                }
            )

        # POST /products/reservations/{id}/release
        # POST /products/reservations/{id}/commit
        if (
            len(parts) == 4
            and parts[0] == "products"
            and parts[1] == "reservations"
            and parts[3] in ("release", "commit")
        ):
            reservation_id = parts[2]
            action = parts[3]

            if action == "release":
                success = inventory.release(reservation_id)
            else:
                success = inventory.commit(reservation_id)

            if not success:
                return self.reply(
                    409,
                    {"error": "Reservation operation failed"}
                )

            return self.reply(
                200,
                {
                    "message": f"Reservation {action} successful",
                    "reservation_id": reservation_id
                }
            )

        return self.reply(404, {"error": "Endpoint not found"})

    def log_message(self, format, *args):
        print(f"[Product Service] {format % args}")


if __name__ == "__main__":
    print(f"Product Service: http://{HOST}:{PORT}/products")

    ThreadingHTTPServer(
        (HOST, PORT),
        ProductHandler
    ).serve_forever()
