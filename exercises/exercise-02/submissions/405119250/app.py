
from flask import Flask, jsonify

app = Flask(__name__)

students = [
    {
        "id": 1,
        "name": "Ali",
        "major": "Computer Engineering"
    },
    {
        "id": 2,
        "name": "Reza",
        "major": "Software Engineering"
    },
    {
        "id": 3,
        "name": "Sara",
        "major": "Information Technology"
    }
]


@app.route("/", methods=["GET"])
def home():
    return "Welcome to Student Web Service"


@app.route("/students", methods=["GET"])
def get_students():
    return jsonify(students)


# OpenAPI Documentation
@app.route("/openapi.json")
def openapi():
    return jsonify({
        "openapi": "3.0.3",
        "info": {
            "title": "Student Web Service",
            "description": "A simple web service built with Python and Flask",
            "version": "1.0.0"
        },
        "servers": [
            {"url": "/"}
        ],
        "paths": {
            "/students": {
                "get": {
                    "summary": "Get all students",
                    "description": "Returns the list of all students",
                    "tags": ["Students"],
                    "responses": {
                        "200": {
                            "description": "Successful response",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "array",
                                        "items": {
                                            "type": "object",
                                            "properties": {
                                                "id": {"type": "integer"},
                                                "name": {"type": "string"},
                                                "major": {"type": "string"}
                                            }
                                        }
                                    },
                                    "example": students
                                }
                            }
                        }
                    }
                }
            }
        }
    })


# Scalar API Documentation
@app.route("/scalar")
def scalar():
    return """
    <!DOCTYPE html>
    <html>
        <head>
            <title>Student API Documentation</title>
            <meta charset="utf-8">
            <meta name="viewport"
                  content="width=device-width, initial-scale=1">
        </head>
        <body>
            <div id="app"></div>

            <script src="https://cdn.jsdelivr.net/npm/@scalar/api-reference"></script>

            <script>
                Scalar.createApiReference('#app', {
                    url: '/openapi.json',
                    theme: 'default'
                });
            </script>
        </body>
    </html>
    """


if __name__ == "__main__":
    app.run(debug=True, port=8000)
