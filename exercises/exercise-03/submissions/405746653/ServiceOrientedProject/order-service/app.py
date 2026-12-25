from flask import Flask, jsonify, request
import requests

app = Flask(__name__)

orders = []

@app.route("/orders", methods=["POST"])
def create_order():

    data = request.get_json()

    product = data["product"]
    quantity = data["quantity"]
    price = data["price"]

    # Send request to Pricing Service
    response = requests.post(
        "http://127.0.0.1:3000/calculate",
        json={
            "price": price,
            "quantity": quantity
        }
    )

    pricing_result = response.json()

    order = {
        "id": len(orders) + 1,
        "product": product,
        "quantity": quantity,
        "price": price,
        "finalPrice": pricing_result["finalPrice"]
    }

    orders.append(order)

    return jsonify(order), 201


@app.route("/orders", methods=["GET"])
def get_orders():

    return jsonify(orders)


if __name__ == "__main__":
    app.run(port=5000, debug=True)