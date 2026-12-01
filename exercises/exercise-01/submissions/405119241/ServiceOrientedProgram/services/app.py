from flask import Flask, jsonify, request, render_template_string

app = Flask(__name__)

current_message = "Welcome to the web service!"


@app.get("/")
def display_message():
    return render_template_string(
        "<h1>Web Service</h1><p>{{ message }}</p>",
        message=current_message
    )


@app.post("/message")
def receive_message():
    global current_message

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "A JSON object is required."}), 400

    message = data.get("message")

    if not isinstance(message, str) or not message.strip():
        return jsonify({"error": "A non-empty text message is required."}), 400

    current_message = message

    return jsonify({
        "status": "success",
        "message": current_message
    }), 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
