
from flask import Flask, request, jsonify
from database import get_db_connection

app = Flask(__name__)


@app.route("/payments", methods=["POST"])
def create_payment():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "message": "Invalid JSON data"
        }), 400

    order_id = data.get("order_id")
    amount = data.get("amount")

    if type(order_id) is not int or order_id <= 0:
        return jsonify({
            "message": "Order ID must be a positive integer"
        }), 400

    if type(amount) not in (int, float) or amount <= 0:
        return jsonify({
            "message": "Amount must be a positive number"
        }), 400

    connection = get_db_connection()

    cursor = connection.execute("""
        INSERT INTO payments (order_id, amount, status)
        VALUES (?, ?, ?)
    """, (order_id, amount, "Success"))

    connection.commit()

    payment_id = cursor.lastrowid

    payment = connection.execute(
        "SELECT * FROM payments WHERE id = ?",
        (payment_id,)
    ).fetchone()

    connection.close()

    return jsonify(dict(payment)), 201


@app.route("/payments", methods=["GET"])
def get_payments():

    connection = get_db_connection()

    payments = connection.execute(
        "SELECT * FROM payments"
    ).fetchall()

    connection.close()

    return jsonify([dict(payment) for payment in payments])


@app.route("/payments/<int:payment_id>", methods=["GET"])
def get_payment(payment_id):

    connection = get_db_connection()

    payment = connection.execute(
        "SELECT * FROM payments WHERE id = ?",
        (payment_id,)
    ).fetchone()

    connection.close()

    if payment is None:
        return jsonify({
            "message": "Payment not found"
        }), 404

    return jsonify(dict(payment))


if __name__ == "__main__":
    app.run(port=5001, debug=True)
