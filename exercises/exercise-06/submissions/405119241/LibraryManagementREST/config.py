"""Addresses and database directory shared by the client and services."""
import os
from pathlib import Path

HOST = "127.0.0.1"
MEMBER_PORT = int(os.getenv("LIBRARY_MEMBER_PORT", "5001"))
BOOK_PORT = int(os.getenv("LIBRARY_BOOK_PORT", "5002"))
LOAN_PORT = int(os.getenv("LIBRARY_LOAN_PORT", "5003"))

MEMBER_URL = f"http://{HOST}:{MEMBER_PORT}"
BOOK_URL = f"http://{HOST}:{BOOK_PORT}"
LOAN_URL = f"http://{HOST}:{LOAN_PORT}"

DATA_DIR = Path(os.getenv("LIBRARY_DATA_DIR", Path(__file__).parent / "data"))
