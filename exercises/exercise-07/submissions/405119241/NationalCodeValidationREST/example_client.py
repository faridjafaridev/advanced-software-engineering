"""A separate consumer that calls the API using HTTP, not Python imports."""
import httpx

API_URL = "http://127.0.0.1:8000/validations"


def main():
    code = input("Enter a fictional national code: ")
    try:
        response = httpx.post(API_URL, json={"code": code}, timeout=5, trust_env=False)
        response.raise_for_status()
        result = response.json()
        print("Valid format:", result["is_valid"])
        print("Message:", result["message"])
    except httpx.HTTPStatusError as error:
        print("API error:", error.response.status_code, error.response.text)
    except httpx.RequestError:
        print("Could not reach the service. Start it with python main.py.")


if __name__ == "__main__":
    main()
