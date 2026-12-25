# Exercise 2 - COM Calculator Component

**Student Name:** Roya Moslemi
**Student Number:** 405746653

**Programming Language:** Python

**Standard:** COM (Component Object Model)

**Project Description:**

This exercise implements a calculator component using the COM standard. The component supports addition, subtraction, multiplication, and division.

**Project Structure:**
- `COMCalculatorProject/calculator_server.py`: COM server implementation.
- `COMCalculatorProject/calculator_client.py`: Client application.
- `COMCalculatorProject/README.md`: Project documentation.
- `COMCalculatorProject/requirements.txt`: Project dependencies.

**Dependencies:**
- Python 3
- pywin32

**How to Run:**

1. Install dependencies:
   `pip install -r requirements.txt`
2. Register and run the COM server:
   `python calculator_server.py`
3. In another terminal, run the client:
   `python calculator_client.py`

**Note:** This project is designed for Windows because it uses Windows COM services.