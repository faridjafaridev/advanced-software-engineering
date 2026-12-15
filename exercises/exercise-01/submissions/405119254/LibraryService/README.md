# Library Service

## Project Description
This project is a small Service-Oriented Application developed using Python.

It provides basic library management services through a service class called `LibraryService`.

## Services (Methods)

The application provides three main methods:

1. **add_book(title):** Adds a new book to the library.
2. **search_book(title):** Searches for a book by its title.
3. **borrow_book(title):** Allows users to borrow an available book.

## Project Structure

```text
LibraryService/
│
├── library_service.py
├── main.py
└── README.md
```

## Architecture

The application consists of two main parts:

- **Service Provider:** `LibraryService` provides the library operations.
- **Service Consumer:** `main.py` uses the methods provided by the service.

The service logic is separated from the main application.

## Technologies
- Python 3
- Object-Oriented Programming

## How to Run

Run the following command:

```bash
python main.py
```

## Testing

The following operations were tested successfully:

- Adding a new book.
- Searching for an existing book.
- Borrowing an available book.
- Preventing a book from being borrowed twice.

## Conclusion

This project demonstrates a simple service-oriented design by separating service operations from the main application.
