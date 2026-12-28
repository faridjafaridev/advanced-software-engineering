"""Real HTTP integration tests using separate temporary databases."""
import os
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


class LibraryIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.processes = []
        cls.addClassCleanup(cls.stop_services)

        # Select different ports, so normal project data is never touched.
        ports = set()
        while len(ports) < 3:
            ports.add(free_port())
        member_port, book_port, loan_port = ports
        cls.member = f"http://127.0.0.1:{member_port}"
        cls.book = f"http://127.0.0.1:{book_port}"
        cls.loan = f"http://127.0.0.1:{loan_port}"
        cls.env = dict(os.environ, LIBRARY_DATA_DIR=cls.temp.name,
                       LIBRARY_MEMBER_PORT=str(member_port),
                       LIBRARY_BOOK_PORT=str(book_port),
                       LIBRARY_LOAN_PORT=str(loan_port))
        cls.start_services()

    @classmethod
    def start_services(cls):
        servers = [
            ("services.member_service", cls.member),
            ("services.book_service", cls.book),
            ("services.loan_service", cls.loan),
        ]
        for module, url in servers:
            process = subprocess.Popen(
                [sys.executable, "-m", module], env=cls.env, cwd=ROOT,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            cls.processes.append(process)
            for _ in range(100):
                if process.poll() is not None:
                    raise RuntimeError(f"{module} stopped during startup.")
                try:
                    if requests.get(url + "/health", timeout=0.3).ok:
                        break
                except requests.RequestException:
                    pass
                time.sleep(0.1)
            else:
                raise RuntimeError(f"{module} failed to start.")

    @classmethod
    def stop_services(cls):
        for process in cls.processes:
            if process.poll() is None:
                process.terminate()
        for process in cls.processes:
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
        cls.processes.clear()

    def call(self, method, url, code, data=None):
        response = requests.request(method, url, json=data, timeout=10)
        self.assertEqual(response.status_code, code, response.text)
        return response.json()

    def member_id(self, name="Test member"):
        return self.call("POST", self.member + "/members", 201, {"name": name})["id"]

    def book_id(self, copies=1):
        return self.call("POST", self.book + "/books", 201, {
            "title": "Test book", "author": "Test author", "total_copies": copies,
        })["id"]

    def borrow(self, member, book, code=201):
        return self.call("POST", self.loan + "/loans", code,
                         {"member_id": member, "book_id": book})

    def return_loan(self, loan, code=200):
        return self.call("PATCH", self.loan + f"/loans/{loan}", code,
                         {"status": "returned"})

    def withdraw(self, member, code=200):
        return self.call("PUT", self.member + f"/members/{member}/withdrawal", code)

    def test_complete_workflow(self):
        first, second = self.member_id(), self.member_id()
        book = self.book_id(2)
        loan1 = self.borrow(first, book)
        loan2 = self.borrow(first, book)
        self.borrow(second, book, 409)  # all copies are borrowed
        self.withdraw(first, 409)  # cannot leave with active loans
        self.return_loan(loan1["id"])
        self.withdraw(first, 409)  # another book is still borrowed
        self.return_loan(loan1["id"], 409)  # no double return
        self.return_loan(loan2["id"])
        self.withdraw(first)
        self.withdraw(first)  # repeated PUT is idempotent
        self.borrow(first, book, 409)  # withdrawn member cannot borrow
        loan3 = self.borrow(second, book)
        self.return_loan(loan3["id"])

        history = self.call("GET", self.loan + f"/loans?member_id={first}", 200)
        self.assertEqual(len(history), 2)
        self.assertTrue(all(item["status"] == "returned" for item in history))

    def test_invalid_inputs_and_unknown_ids(self):
        self.call("POST", self.member + "/members", 400, {"name": " "})
        self.call("POST", self.book + "/books", 400,
                  {"title": "A", "author": "B", "total_copies": True})
        self.call("POST", self.book + "/books", 400,
                  {"title": "A", "author": "B", "total_copies": 0})
        self.call("POST", self.loan + "/loans", 400, {"member_id": "1", "book_id": 1})
        self.call("POST", self.loan + "/loans", 400)
        member, book = self.member_id(), self.book_id()
        self.borrow(999999, book, 404)
        self.borrow(member, 999999, 404)
        self.withdraw(999999, 404)
        self.return_loan(999999, 404)
        self.call("GET", self.loan + "/loans?status=invalid", 400)
        self.call("GET", self.loan + "/loans?member_id=-1", 400)
        self.call("GET", self.loan + "/loans?book_id=abc", 400)

    def test_catalogue_and_history(self):
        member = self.member_id("Amir")
        book = self.book_id()
        self.assertEqual(self.call("GET", self.member + f"/members/{member}", 200)["name"], "Amir")
        self.assertEqual(self.call("GET", self.book + f"/books/{book}", 200)["total_copies"], 1)
        loan = self.borrow(member, book)
        active = self.call("GET", self.loan + f"/loans?book_id={book}&status=active", 200)
        self.assertEqual(len(active), 1)
        self.assertEqual(self.call("GET", self.loan + f"/loans/{loan['id']}", 200)["status"], "active")
        self.return_loan(loan["id"])
        self.assertEqual(self.call("GET", self.loan + f"/loans?book_id={book}&status=active", 200), [])
        self.withdraw(member)
        withdrawals = self.call("GET", self.loan + "/withdrawals", 200)
        self.assertIn(member, [item["member_id"] for item in withdrawals])

    def test_last_copy_concurrency(self):
        members = [self.member_id() for _ in range(2)]
        book = self.book_id()
        def borrow(member):
            return requests.post(self.loan + "/loans",
                                 json={"member_id": member, "book_id": book},
                                 timeout=10).status_code
        with ThreadPoolExecutor(max_workers=2) as executor:
            statuses = sorted(executor.map(borrow, members))
        self.assertEqual(statuses, [201, 409])

    def test_withdrawal_and_borrow_concurrency(self):
        member, book = self.member_id(), self.book_id()
        with ThreadPoolExecutor(max_workers=2) as executor:
            borrow = executor.submit(requests.post, self.loan + "/loans",
                                     json={"member_id": member, "book_id": book},
                                     timeout=10)
            withdraw = executor.submit(requests.put,
                                        self.member + f"/members/{member}/withdrawal",
                                        timeout=10)
            results = (borrow.result().status_code, withdraw.result().status_code)
        self.assertIn(results, [(201, 409), (409, 200)])

    def test_persistence_after_restart(self):
        member, book = self.member_id(), self.book_id()
        loan = self.borrow(member, book)
        self.stop_services()
        self.start_services()
        self.assertEqual(self.call("GET", self.loan + f"/loans/{loan['id']}", 200)["status"], "active")
        self.withdraw(member, 409)
        self.return_loan(loan["id"])
        self.withdraw(member)


if __name__ == "__main__":
    unittest.main()
