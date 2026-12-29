from flask import Flask, request

app = Flask(__name__)

@app.route("/")
def calculator():
    return """
        <h2>Simple Calculator</h2>
        <form action="/add">
            <input type="number" name="a" placeholder="First number">
            <input type="number" name="b" placeholder="Second number">
            <button type="submit">Add</button>
        </form>
    """

@app.route("/add")
def add():
    a = float(request.args.get("a"))
    b = float(request.args.get("b"))
    return f"<h2>Result: {a + b}</h2>"

if __name__ == "__main__":
    app.run()