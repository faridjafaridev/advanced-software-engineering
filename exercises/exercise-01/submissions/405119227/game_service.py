from flask import Flask, jsonify

app = Flask(__name__)


class GameService:
    def __init__(self):
        self.games = {
            1: {"name": "Elden Ring", "price": 60, "released": True, "sales": 0},
            2: {"name": "FIFA 25", "price": 50, "released": True, "sales": 0},
            3: {"name": "GTA 7", "price": 70, "released": False, "sales": 0},
        }

    def get_all(self):
        return self.games

    def get_by_id(self, game_id):
        return self.games.get(game_id)

    def sell(self, game_id):
        if game_id not in self.games:
            return False
        self.games[game_id]["sales"] += 1
        return True


game_service = GameService()


@app.route("/games", methods=["GET"])
def get_games():
    return jsonify(game_service.get_all())


@app.route("/games/<int:game_id>", methods=["GET"])
def get_game(game_id):
    game = game_service.get_by_id(game_id)
    if game is None:
        return jsonify({"error": "game not found"}), 404
    return jsonify(game)


@app.route("/games/<int:game_id>/sell", methods=["GET"])
def sell_game(game_id):
    if not game_service.sell(game_id):
        return jsonify({"error": "game not found"}), 404
    return jsonify({"message": "sale recorded"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
