"""Terminal client. All library operations use HTTP/JSON requests."""
from collections import Counter

from config import MEMBER_URL, BOOK_URL, LOAN_URL
from services.common import APIError, api_request


def read_id(prompt):
    try:
        value = int(input(prompt))
    except ValueError:
        raise ValueError("Please enter a positive integer.")
    if value < 1:
        raise ValueError("Please enter a positive integer.")
    return value


def register_member():
    name = input("Member name: ").strip()
    member = api_request("POST", f"{MEMBER_URL}/members", {"name": name})
    print(f"Member registered. ID: {member['id']}")


def list_members():
    members = api_request("GET", f"{MEMBER_URL}/members")
    withdrawals = api_request("GET", f"{LOAN_URL}/withdrawals")
    withdrawn_ids = {item["member_id"] for item in withdrawals}

    print("\n--- Members ---")
    if not members:
        print("No members registered.")
    for member in members:
        status = "Withdrawn" if member["id"] in withdrawn_ids else "Active"
        print(f"{member['id']} | {member['name']} | {status}")


def withdraw_member():
    list_members()
    member_id = read_id("Member ID to withdraw: ")
    api_request("PUT", f"{MEMBER_URL}/members/{member_id}/withdrawal")
    print("Membership ended successfully. The member's history is preserved.")


def add_book():
    title = input("Book title: ").strip()
    author = input("Author: ").strip()
    copies = read_id("Number of copies: ")
    book = api_request("POST", f"{BOOK_URL}/books", {
        "title": title, "author": author, "total_copies": copies,
    })
    print(f"Book added. ID: {book['id']}")


def list_books():
    books = api_request("GET", f"{BOOK_URL}/books")
    active_loans = api_request("GET", f"{LOAN_URL}/loans?status=active")
    borrowed_copies = Counter(loan["book_id"] for loan in active_loans)

    print("\n--- Books ---")
    if not books:
        print("No books registered.")
    for book in books:
        available = book["total_copies"] - borrowed_copies[book["id"]]
        print(
            f"{book['id']} | {book['title']} by {book['author']} | "
            f"Available: {available}/{book['total_copies']}"
        )


def borrow_book():
    list_members()
    list_books()
    member_id = read_id("Member ID: ")
    book_id = read_id("Book ID: ")
    loan = api_request("POST", f"{LOAN_URL}/loans", {
        "member_id": member_id, "book_id": book_id,
    })
    print(f"Book borrowed successfully. Loan ID: {loan['id']}")


def list_loans(status="all"):
    loans = api_request("GET", f"{LOAN_URL}/loans?status={status}")
    print("\n--- Loans ---")
    if not loans:
        print("No matching loans.")
    for loan in loans:
        print(
            f"Loan {loan['id']} | Member {loan['member_id']} | "
            f"Book {loan['book_id']} | {loan['status']} | "
            f"Borrowed: {loan['borrowed_at']} | "
            f"Returned: {loan['returned_at'] or '-'}"
        )


def return_book():
    list_loans("active")
    loan_id = read_id("Loan ID to return: ")
    api_request("PATCH", f"{LOAN_URL}/loans/{loan_id}", {"status": "returned"})
    print("Book returned successfully. The copy is available again.")


def main():
    menu = {
        "1": ("Register a member", register_member),
        "2": ("List members", list_members),
        "3": ("End a membership", withdraw_member),
        "4": ("Add a book", add_book),
        "5": ("List books and availability", list_books),
        "6": ("Borrow a book", borrow_book),
        "7": ("Return a book", return_book),
        "8": ("Show loan history", list_loans),
    }

    while True:
        print("\n========== Library Management ==========")
        for key, (label, _) in menu.items():
            print(f"{key}. {label}")
        print("0. Exit")
        try:
            choice = input("Choose an option: ").strip()
            if choice == "0":
                print("Goodbye.")
                return
            if choice not in menu:
                print("Invalid option.")
                continue
            menu[choice][1]()
        except (APIError, ValueError) as error:
            print(f"Error: {error}")
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye.")
            return


if __name__ == "__main__":
    main()
