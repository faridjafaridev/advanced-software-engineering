
from flask import Flask, request, jsonify
import requests
from database import get_db_connection

app = Flask(__name__)

PRODUCT_SERVICE_URL = "http://localhost:3000"
PAYMENT_SERVICE_URL = "http://localhost:5001"


@app.route("/orders", methods=["POST"])
def create_order():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "message": "Invalid JSON data"
        }), 400

    product_id = data.get("product_id")
    quantity = data.get("quantity")

    if type(product_id) is not int or product_id <= 0:
        return jsonify({
            "message": "Product ID must be a positive integer"
        }), 400

    if type(quantity) is not int or quantity <= 0:
        return jsonify({
            "message": "Quantity must be a positive integer"
        }), 400

    # Get product information
    try:
        response = requests.get(
            f"{PRODUCT_SERVICE_URL}/products/{product_id}",
            timeout=5
        )
    except requests.RequestException:
        return jsonify({
            "message": "Product Service is unavailable"
        }), 503

    if response.status_code != 200:
        return jsonify({
            "message": "Product not found"
        }), 404

    product = response.json()

    if quantity > product["stock"]:
        return jsonify({
            "message": "Insufficient stock"
        }), 400

    total_price = product["price"] * quantity

    # Generate the next order ID
    connection = get_db_connection()

    result = connection.execute(
        "SELECT COALESCE(MAX(id), 0) + 1 AS next_id FROM orders"
    ).fetchone()

    order_id = result["next_id"]
    connection.close()

    # Send payment request
    try:
        payment_response = requests.post(
            f"{PAYMENT_SERVICE_URL}/payments",
            json={
                "order_id": order_id,
                "amount": total_price
            },
            timeout=5
        )
    except requests.RequestException:
        return jsonify({
            "message": "Payment Service is unavailable"
        }), 503

    if payment_response.status_code != 201:
        return jsonify({
            "message": "Payment failed"
        }), 400

    payment = payment_response.json()

    # Update product stock
    try:
        stock_response = requests.patch(
            f"{PRODUCT_SERVICE_URL}/products/{product_id}/stock",
            json={"quantity": quantity},
            timeout=5
        )
    except requests.RequestException:
        return jsonify({
            "message": "Payment succeeded but stock update failed"
        }), 503

    if stock_response.status_code != 200:
        return jsonify({
            "message": "Payment succeeded but stock update failed"
        }), 400

    # Save order in SQLite
    connection = get_db_connection()

    connection.execute("""
        INSERT INTO orders
        (id, product_id, product_name, quantity,
         total_price, status, payment_id)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        order_id,
        product_id,
        product["name"],
        quantity,
        total_price,
        "Confirmed",
        payment["id"]
    ))

    connection.commit()
    connection.close()

    order = {
        "id": order_id,
        "product_id": product_id,
        "product_name": product["name"],
        "quantity": quantity,
        "total_price": total_price,
        "status": "Confirmed",
        "payment_id": payment["id"]
    }

    return jsonify(order), 201


@app.route("/orders", methods=["GET"])
def get_orders():

    connection = get_db_connection()

    orders = connection.execute(
        "SELECT * FROM orders"
    ).fetchall()

    connection.close()

    return jsonify([dict(order) for order in orders])


@app.route("/orders/<int:order_id>", methods=["GET"])
def get_order(order_id):

    connection = get_db_connection()

    order = connection.execute(
        "SELECT * FROM orders WHERE id = ?",
        (order_id,)
    ).fetchone()

    connection.close()

    if order is None:
        return jsonify({
            "message": "Order not found"
        }), 404

    return jsonify(dict(order))


if __name__ == "__main__":
    app.run(port=5000, debug=True)
