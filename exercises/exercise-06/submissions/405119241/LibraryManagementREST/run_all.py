"""Optional convenience script: start all three services, then the menu."""
import subprocess
import sys
import time
from pathlib import Path

import requests

from config import MEMBER_URL, BOOK_URL, LOAN_URL, DATA_DIR
from main import main

ROOT = Path(__file__).resolve().parent
SERVICES = [
    ("services.member_service", MEMBER_URL),
    ("services.book_service", BOOK_URL),
    ("services.loan_service", LOAN_URL),
]


def wait_until_ready(process, url):
    for _ in range(50):
        if process.poll() is not None:
            raise RuntimeError(f"Service failed to start: {url}")
        try:
            response = requests.get(f"{url}/health", timeout=0.3)
            if response.ok and response.json().get("status") == "ok":
                return
        except (requests.RequestException, ValueError):
            pass
        time.sleep(0.1)
    raise RuntimeError(f"Service did not start: {url}")


def run():
    processes = []
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    try:
        for module, url in SERVICES:
            # Prevent accidental use of another already-running server.
            try:
                requests.get(url, timeout=0.3)
            except requests.ConnectionError:
                pass
            except requests.RequestException as error:
                raise RuntimeError(f"Port is not available: {url}") from error
            else:
                raise RuntimeError(f"An HTTP server is already running at {url}")

            log_path = DATA_DIR / f"{module.split('.')[-1]}.log"
            with log_path.open("w", encoding="utf-8") as log:
                process = subprocess.Popen(
                    [sys.executable, "-m", module],
                    cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
                )
            processes.append(process)
            wait_until_ready(process, url)
            print(f"Started {module.split('.')[-1]} at {url}")

        main()
    except RuntimeError as error:
        print(f"Startup error: {error}")
        print(f"Check the service logs in {DATA_DIR}")
    except KeyboardInterrupt:
        print("\nStopping services.")
    finally:
        for process in processes:
            if process.poll() is None:
                process.terminate()
        for process in processes:
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


if __name__ == "__main__":
    run()
