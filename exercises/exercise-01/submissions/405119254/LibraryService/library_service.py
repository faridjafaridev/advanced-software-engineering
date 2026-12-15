
class LibraryService:

    def __init__(self):
        self.books = []

    # Add a new book
    def add_book(self, title):
        self.books.append({
            "title": title,
            "available": True
        })
        return f"Book '{title}' added successfully."

    # Search for a book
    def search_book(self, title):
        for book in self.books:
            if book["title"].lower() == title.lower():
                return book

        return "Book not found."

    # Borrow a book
    def borrow_book(self, title):
        for book in self.books:
            if book["title"].lower() == title.lower():
                if book["available"]:
                    book["available"] = False
                    return f"You borrowed '{title}' successfully."
                else:
                    return "This book is not available."

        return "Book not found."
