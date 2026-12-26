
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from datetime import datetime
from urllib.parse import urlparse
from threading import Lock


HOST = "127.0.0.1"
PORT = 8003

payments = []
payment_counter = 1
payments_lock = Lock()


class PaymentServiceHandler(BaseHTTPRequestHandler):

    def send_json(self, status_code, data):
        response = json.dumps(data).encode("utf-8")

        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)

    def do_POST(self):
        global payment_counter

        path = urlparse(self.path).path

        if path != "/payments":
            self.send_json(404, {
                "success": False,
                "message": "Endpoint not found"
            })
            return

        try:
            content_length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(content_length))

            order_id = data.get("order_id")
            amount = data.get("amount")
            payment_method = data.get("payment_method", "simulation")
            simulate_failure = data.get("simulate_failure", False)

            if order_id is None or amount is None:
                self.send_json(400, {
                    "success": False,
                    "message": "order_id and amount are required"
                })
                return

            if (
                isinstance(amount, bool)
                or not isinstance(amount, (int, float))
                or amount <= 0
            ):
                self.send_json(400, {
                    "success": False,
                    "message": "amount must be a positive number"
                })
                return

            if not isinstance(simulate_failure, bool):
                self.send_json(400, {
                    "success": False,
                    "message": "simulate_failure must be a boolean"
                })
                return

            with payments_lock:
                payment_id = f"PAY-{payment_counter:04d}"
                payment_counter += 1

                status = "failed" if simulate_failure else "successful"

                payment = {
                    "payment_id": payment_id,
                    "order_id": order_id,
                    "amount": amount,
                    "payment_method": payment_method,
                    "status": status,
                    "created_at": datetime.now().isoformat()
                }

                payments.append(payment)

            self.send_json(201, {
                "success": status == "successful",
                "message": (
                    "Payment completed successfully"
                    if status == "successful"
                    else "Payment failed"
                ),
                "payment": payment
            })

        except (json.JSONDecodeError, UnicodeDecodeError, ValueError):
            self.send_json(400, {
                "success": False,
                "message": "Invalid request data"
            })

        except Exception as error:
            self.send_json(500, {
                "success": False,
                "message": "Internal server error"
            })

    def do_GET(self):
        path = urlparse(self.path).path

        with payments_lock:
            if path == "/payments":
                self.send_json(200, {
                    "payments": payments
                })
                return

            parts = path.strip("/").split("/")

            if len(parts) == 2 and parts[0] == "payments":
                payment_id = parts[1]

                payment = next(
                    (
                        item for item in payments
                        if item["payment_id"] == payment_id
                    ),
                    None
                )

                if payment is None:
                    self.send_json(404, {
                        "success": False,
                        "message": "Payment not found"
                    })
                    return

                self.send_json(200, payment)
                return

            if (
                len(parts) == 3
                and parts[0] == "payments"
                and parts[1] == "order"
            ):
                order_id = parts[2]

                order_payments = [
                    item for item in payments
                    if str(item["order_id"]) == order_id
                ]

                self.send_json(200, {
                    "order_id": order_id,
                    "payments": order_payments
                })
                return

        self.send_json(404, {
            "success": False,
            "message": "Endpoint not found"
        })

    def log_message(self, format, *args):
        print(f"[Payment Service] {format % args}")


if __name__ == "__main__":
    server = ThreadingHTTPServer(
        (HOST, PORT),
        PaymentServiceHandler
    )

    print(f"Payment Service is running at http://{HOST}:{PORT}")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nPayment Service stopped.")
        server.server_close()
