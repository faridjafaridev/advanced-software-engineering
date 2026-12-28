from datetime import datetime, timezone
from flask import Flask, jsonify, render_template, request
from services import clustering_service, data_service

app = Flask(__name__)

# One latest successful report, held in memory for this local prototype.
latest_report = None


@app.post("/cluster")
def cluster():
    global latest_report
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify(error="Send a JSON object."), 400

    trace = []
    try:
        # Revalidate at the HTTP boundary: other clients may bypass main.py.
        k = payload["k"]
        data = data_service.execute(payload["data"], k, 3)
        seed = payload.get("random_seed")
        max_iterations = payload.get("max_iterations", 1000)
        result = clustering_service.execute(
            data, k, seed, max_iterations, trace=trace
        )
    except (KeyError, TypeError, ValueError, OverflowError) as exc:
        return jsonify(error=str(exc)), 400
    except RuntimeError as exc:
        return jsonify(error=str(exc)), 422

    # Publish only a complete successful report. Each request owns its trace.
    latest_report = {
        "data": data,
        "k": k,
        "seed": seed,
        "max_iterations": max_iterations,
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "result": result,
        "trace": trace,
    }
    return jsonify(result)


@app.get("/")
def report():
    return render_template("report.html", report=latest_report), 200, {
        "Cache-Control": "no-store"
    }


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
