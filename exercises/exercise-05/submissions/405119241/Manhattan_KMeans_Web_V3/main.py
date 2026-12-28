import json
import requests
from services import result_service

# ==================== Configuration ====================

# Optional manual input: uncomment this block and comment out the DATA
# list below. Feature validation is handled by the Java web service.
# DATA = []
# print("Enter 3 numerical features separated by spaces.")
# print("Press Enter on an empty line to finish.")
# while True:
#     entry = input(f"Sample {len(DATA) + 1}: ").strip()
#     if not entry:
#         break
#     try:
#         DATA.append([float(value) for value in entry.split()])
#     except ValueError:
#         print("Invalid input. Please enter numerical values.")

DATA = [
    [3, 4, 7],
    [6, 5, 2],
    [6, 6, 3],
    [5, 2, 7],
    [4, 3, 2],
    [5, 5, 9],
]
K = 2
N_FEATURES = 3
RANDOM_SEED = None  # Set to 42 for reproducible testing.
MAX_ITERATIONS = 1000
SERVICE_URL = "http://127.0.0.1:5000"
VALIDATION_SERVICE_URL = "http://127.0.0.1:5001"


def validate_via_java(data, k, n_features):
    # Encode the request as text: k, feature count, then one row per sample.
    # These type checks only ensure that the Python data can be serialized.
    if not isinstance(data, (list, tuple)):
        raise TypeError("Dataset must be a list or tuple of samples.")

    lines = [json.dumps(k), json.dumps(n_features)]

    for row in data:
        if not isinstance(row, (list, tuple)):
            raise TypeError("Each sample must be a list or tuple.")
        lines.append(",".join(json.dumps(value) for value in row))

    try:
        response = requests.post(
            f"{VALIDATION_SERVICE_URL}/validate",
            data="\n".join(lines).encode("utf-8"),
            headers={"Content-Type": "text/plain; charset=utf-8"},
            timeout=10,
        )
        response.raise_for_status()
        return response.json()["data"]
    except requests.RequestException as exc:
        detail = str(exc)
        if exc.response is not None:
            try:
                detail = exc.response.json().get("error", detail)
            except (ValueError, AttributeError):
                pass
        raise RuntimeError(f"Java validation web service: {detail}") from exc


def main():
    # Service 1: Independent Java validation via HTTP.
    validated_data = validate_via_java(DATA, K, N_FEATURES)

    # Service 2: Remote clustering via HTTP.
    try:
        response = requests.post(
            f"{SERVICE_URL}/cluster",
            json={
                "data": validated_data,
                "k": K,
                "random_seed": RANDOM_SEED,
                "max_iterations": MAX_ITERATIONS,
            },
            timeout=60,
        )
        response.raise_for_status()
        clustering_result = response.json()
    except requests.RequestException as exc:
        detail = str(exc)
        if exc.response is not None:
            try:
                detail = exc.response.json().get("error", detail)
            except (ValueError, AttributeError):
                pass
        raise RuntimeError(f"Clustering web service: {detail}") from exc

    # Service 3: Local output, identical to the previous version.
    final_result = result_service.execute(validated_data, clustering_result)
    result_service.display_results(final_result)
    return final_result


if __name__ == "__main__":
    main()
