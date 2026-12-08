import requests
from services import data_service, result_service

# ==================== Configuration ====================

# Optional manual input: uncomment this block and comment out the DATA
# list below. Feature validation remains in data_service.py.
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


def main():
    # Service 1: Local validation.
    validated_data = data_service.execute(DATA, K, N_FEATURES)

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
