# Manhattan K-Means — Web service version

Python client validates three-feature samples, POSTs JSON to a local Flask server, and prints the same formatted result as the original project. The server captures the actual calculation trace and renders the latest successful run at its home page.

## Run (from this directory)

1. `python -m pip install -r requirements.txt`
2. Terminal 1: `python -m services.app`
3. Terminal 2: `python main.py`
4. Open `http://127.0.0.1:5000/` in your browser and refresh after each run.

Set `RANDOM_SEED = 42` in `main.py` to reproduce the sample output. `None` uses random initialization. The commented manual-input block is optional; do not enable it alongside the hardcoded dataset.

## Files

- `main.py`: client/orchestrator, HTTP request, same terminal output.
- `services/data_service.py`: original validation, unchanged; also reused by server to validate incoming JSON.
- `services/clustering_service.py`: original math with optional trace capturing actual distances and assignments.
- `services/result_service.py`: original output generation/display, unchanged.
- `services/app.py`: POST /cluster and GET / routes.
- `services/templates/report.html`: browser report, no separate JavaScript or CSS dependencies.

The server stores only the latest successful report in memory. An invalid or non-convergent request returns an HTTP error and leaves the previous report intact. Empty clusters still raise an error. The report is not a live stream, and restarting the server clears it. Three-decimal formatting is display only. Do not expose this development server publicly.
