import os

import requests
from flask import Flask, jsonify

app = Flask(__name__)


class OrderService:
    def __init__(self, game_service_url):
        self.game_service_url = game_service_url.rstrip("/")
        self.orders = []

    def get_all(self):
        return self.orders

    def create_order(self, username, game_id):
        response = requests.get(self.game_service_url + "/games/" + str(game_id), timeout=30)

        if response.status_code == 404:
            return {"error": "game not found"}, 404

        game = response.json()

        if not game["released"]:
            return {"error": "game is not released yet"}, 400

        requests.get(self.game_service_url + "/games/" + str(game_id) + "/sell", timeout=30)

        self.orders.append({"user": username, "game": game["name"], "price": game["price"]})
        return {"message": username + " bought " + game["name"]}, 200


order_service = OrderService(os.environ.get("GAME_SERVICE_URL", "http://localhost:5001"))


@app.route("/", methods=["GET"])
def home():
    return jsonify({"message": "order service is running"})


@app.route("/orders", methods=["GET"])
def get_orders():
    return jsonify(order_service.get_all())


@app.route("/orders/<username>/<int:game_id>", methods=["GET"])
def create_order(username, game_id):
    result, status = order_service.create_order(username, game_id)
    return jsonify(result), status


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002)
