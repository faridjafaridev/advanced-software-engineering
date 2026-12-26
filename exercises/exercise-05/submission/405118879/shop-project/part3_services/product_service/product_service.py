import json
import sys
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "part1_component"))
from inventory import InventoryComponent, Product  # noqa: E402

inventory = InventoryComponent()
inventory.add_product(Product(1, "Laptop", 45000000, 5))
inventory.add_product(Product(2, "Mouse", 500000, 20))
inventory.add_product(Product(3, "Keyboard", 900000, 10))


class ProductHandler(BaseHTTPRequestHandler):
    def reply(self, status, data):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def find(self, text):
        return inventory.find_by_id(int(text)) if text.isdecimal() else None

    def do_GET(self):
        parts = urlparse(self.path).path.strip("/").split("/")
        if parts == ["products"]:
            return self.reply(200, [asdict(p) for p in inventory.get_all()])
        if len(parts) == 2 and parts[0] == "products" and self.find(parts[1]):
            return self.reply(200, asdict(self.find(parts[1])))
        self.reply(404, {"error": "Not found"})

    def do_POST(self):  # /products/{id}/reserve?quantity=n
        url = urlparse(self.path)
        parts = url.path.strip("/").split("/")
        if len(parts) != 3 or parts[0] != "products" or parts[2] != "reserve":
            return self.reply(404, {"error": "Not found"})
        product = self.find(parts[1])
        if not product:
            return self.reply(404, {"error": "Product not found"})
        try:
            quantity = int(parse_qs(url.query)["quantity"][0])
        except (KeyError, ValueError):
            return self.reply(400, {"error": "Bad request"})
        if not inventory.reserve(product.id, quantity):
            return self.reply(409, {"error": "Not enough stock or invalid quantity"})
        self.reply(200, asdict(product))


if __name__ == "__main__":
    print("Product service: http://127.0.0.1:8001/products")
    HTTPServer(("127.0.0.1", 8001), ProductHandler).serve_forever()
