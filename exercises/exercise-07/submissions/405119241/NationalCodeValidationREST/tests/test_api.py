"""Integration tests against a real HTTP server on a temporary local port."""
import socket
import subprocess
import sys
import time
import unittest
import json
from pathlib import Path

import httpx


ROOT = Path(__file__).resolve().parents[1]


class TestNationalCodeAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]

        cls.url = f"http://127.0.0.1:{port}"
        cls.process = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "main:app",
             "--host", "127.0.0.1", "--port", str(port)],
            cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        cls.addClassCleanup(cls.stop_server)
        for _ in range(100):
            if cls.process.poll() is not None:
                raise RuntimeError("The test API server stopped during startup.")
            try:
                if httpx.get(cls.url + "/health", timeout=0.5, trust_env=False).status_code == 200:
                    return
            except httpx.RequestError:
                pass
            time.sleep(0.1)
        raise RuntimeError("The test API server did not start.")

    @classmethod
    def stop_server(cls):
        if cls.process.poll() is None:
            cls.process.terminate()
            try:
                cls.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                cls.process.kill()
                cls.process.wait()

    def validate(self, code, expected, message_part):
        response = httpx.post(self.url + "/validations", json={"code": code}, trust_env=False)
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["is_valid"], expected)
        self.assertIn(message_part, response.json()["message"])
        self.assertEqual(set(response.json()), {"is_valid", "message"})

    def test_valid_code(self):
        self.validate("1234567890", True, "format is valid")

    def test_leading_zero(self):
        self.validate("0123456789", True, "format is valid")

    def test_short_and_long_strings(self):
        for code in ("123456789", "12345678901", ""):
            with self.subTest(code=code):
                self.validate(code, False, "10 characters")

    def test_invalid_characters(self):
        for code in ("123456789A", "123456789 ", "123456789-",
                     "۱۲۳۴۵۶۷۸۹۰", "١٢٣٤٥٦٧٨٩٠"):
            with self.subTest(code=code):
                self.validate(code, False, "digits from 0 to 9")

    def test_format_only(self):
        # Do not introduce a checksum or repeated-digit rule.
        self.validate("0000000000", True, "format is valid")

    def test_wrong_json_types(self):
        for body in ({"code": 1234567890}, {"code": None}, {"code": True},
                     {"code": []}, {}, {"code": "0123456789", "extra": 1},
                     ["0123456789"]):
            with self.subTest(body=body):
                response = httpx.post(self.url + "/validations", json=body, trust_env=False)
                self.assertEqual(response.status_code, 422, response.text)
                self.assertEqual(response.json(), {
                    "error": 'Send a JSON object containing only the string field "code".'
                })

    def test_malformed_json(self):
        response = httpx.post(self.url + "/validations", content="{bad json",
                              headers={"Content-Type": "application/json"}, trust_env=False)
        self.assertEqual(response.status_code, 422)
        self.assertIn("error", response.json())

    def test_missing_body(self):
        response = httpx.post(self.url + "/validations", trust_env=False)
        self.assertEqual(response.status_code, 422)

    def test_health(self):
        response = httpx.get(self.url + "/health", trust_env=False)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_documentation(self):
        for path in ("/docs", "/redoc"):
            response = httpx.get(self.url + path, trust_env=False)
            self.assertEqual(response.status_code, 200)
            self.assertIn("text/html", response.headers["content-type"])
        response = httpx.get(self.url + "/openapi.json", trust_env=False)
        self.assertEqual(response.status_code, 200)
        schema = response.json()
        self.assertIn("post", schema["paths"]["/validations"])
        self.assertIn("422", schema["paths"]["/validations"]["post"]["responses"])
        exported = json.loads((ROOT / "docs" / "openapi.json").read_text(encoding="utf-8"))
        # Schema generator versions can change metadata. Check the public contract.
        self.assertEqual(set(schema["paths"]), set(exported["paths"]))
        self.assertEqual(
            set(schema["paths"]["/validations"]["post"]["responses"]),
            set(exported["paths"]["/validations"]["post"]["responses"]),
        )
        self.assertEqual(schema["components"]["schemas"]["ValidationRequest"]
                         ["properties"]["code"]["type"], "string")

    def test_wrong_method(self):
        response = httpx.get(self.url + "/validations", trust_env=False)
        self.assertEqual(response.status_code, 405)


if __name__ == "__main__":
    unittest.main()
