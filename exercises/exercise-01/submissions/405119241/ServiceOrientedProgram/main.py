import requests

SERVICE_URL = "http://127.0.0.1:5000/message"


def send_message(message):
    try:
        response = requests.post(
            SERVICE_URL,
            json={"message": message},
            timeout=5
        )

        response.raise_for_status()
        result = response.json()

        print("Status:", result["status"])
        print("Displayed message:", result["message"])

    except requests.exceptions.RequestException as error:
        print("Communication failed:", error)


def main():
    message = input("Enter your message: ")
    send_message(message)


if __name__ == "__main__":
    main()
