from flask import Flask
import random
import time

app = Flask(__name__)

transactions = [
    {
        "id": 1001,
        "customer": "John",
        "amount": 250.50,
        "type": "deposit"
    },
    {
        "id": 1002,
        "customer": "Alice",
        "amount": 100.00,
        "type": "withdraw"
    },
    {
        "id": 1003,
        "customer": "David",
        "amount": 500.00,
        "type": "deposit"
    }
]

@app.route("/transactions")
def get_transactions():

    new_transaction = {
        "id": random.randint(1000, 9999),
        "customer": random.choice(
            ["John", "Alice", "David", "Sarah"]
        ),
        "amount": round(
            random.uniform(10, 1000),
            2
        ),
        "type": random.choice(
            ["deposit", "withdraw"]
        )
    }

    result = transactions + [new_transaction]

    data = ""

    for transaction in result:
        data += str(transaction["id"]) + "|" \
                + transaction["customer"] + "|" \
                + str(transaction["amount"]) + "|" \
                + transaction["type"] + "\n"

    return data


@app.route("/health")
def health():
    return {
        "status": "running",
        "time": time.time()
    }


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=8080
    )