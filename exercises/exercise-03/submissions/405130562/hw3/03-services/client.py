import json
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen


def get_json(url):
    with urlopen(url, timeout=5) as response:
        return json.load(response)


scores = sys.argv[1:] or ["8", "14", "18"]
query = urlencode({"score": scores}, doseq=True)

try:
    average = get_json(f"http://127.0.0.1:8000/average?{query}")["average"]
    result = get_json(f"http://127.0.0.1:8001/result/{average}")
    print("Average:", round(average, 2))
    print("Result:", "Pass" if result["passed"] else "Fail")
except HTTPError as error:
    sys.exit(f"HTTP {error.code}: enter integer scores from 0 to 20.")
except (URLError, TimeoutError):
    sys.exit("Check that both services are running on ports 8000 and 8001.")
