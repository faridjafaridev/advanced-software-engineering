"""Integration tests. Start both web services before running."""

import contextlib
import io
import unittest

import requests

import main
from services import clustering_service, result_service


class TestServices(unittest.TestCase):
    def validate(self, body):
        return requests.post(
            main.VALIDATION_SERVICE_URL + "/validate",
            data=body.encode("utf-8"),
            headers={"Content-Type": "text/plain"},
            timeout=10,
        )

    def test_java_valid_data(self):
        response = self.validate("2\n3\n3,4,7\n6.5,-2,3e0")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["data"], [[3, 4, 7], [6.5, -2, 3.0]])

    def test_java_empty_data(self):
        self.assertEqual(self.validate("2\n3").status_code, 400)

    def test_java_invalid_k(self):
        self.assertEqual(self.validate("3\n3\n1,2,3").status_code, 400)

    def test_java_invalid_feature_count(self):
        self.assertEqual(self.validate("1\n3\n1,2").status_code, 400)
        self.assertEqual(self.validate("1\n2\n1,2").status_code, 400)

    def test_java_invalid_value(self):
        for value in ("abc", "\"2\"", "true", "NaN", "1e999"):
            with self.subTest(value=value):
                self.assertEqual(self.validate(f"1\n3\n1,2,{value}").status_code, 400)

    def test_java_rejects_get(self):
        response = requests.get(main.VALIDATION_SERVICE_URL + "/validate", timeout=10)
        self.assertEqual(response.status_code, 405)

    def test_python_direct_api(self):
        response = requests.post(
            main.SERVICE_URL + "/cluster",
            json={"data": main.DATA, "k": main.K, "random_seed": 42},
            timeout=10,
        )
        self.assertEqual(response.status_code, 200)
        expected = clustering_service.execute(main.DATA, main.K, 42)
        self.assertEqual(response.json(), expected)

    def test_python_rejects_invalid_direct_request(self):
        response = requests.post(
            main.SERVICE_URL + "/cluster",
            json={"data": [[1, 2]], "k": 1},
            timeout=10,
        )
        self.assertEqual(response.status_code, 400)

    def test_end_to_end_and_report(self):
        original_seed = main.RANDOM_SEED
        try:
            main.RANDOM_SEED = 42
            with contextlib.redirect_stdout(io.StringIO()):
                actual = main.main()
        finally:
            main.RANDOM_SEED = original_seed

        expected = result_service.execute(
            main.DATA, clustering_service.execute(main.DATA, main.K, 42)
        )
        self.assertEqual(actual, expected)
        report = requests.get(main.SERVICE_URL + "/", timeout=10)
        self.assertEqual(report.status_code, 200)
        self.assertIn("iteration", report.text.lower())


if __name__ == "__main__":
    unittest.main()
