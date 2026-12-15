
from library_service import LibraryService

# Create service
library = LibraryService()

while True:
    print("\n--- Library Service ---")
    print("1. Add Book")
    print("2. Search Book")
    print("3. Borrow Book")
    print("4. Exit")

    choice = input("Choose an option: ")

    if choice == "1":
        title = input("Enter book title: ")
        print(library.add_book(title))

    elif choice == "2":
        title = input("Enter book title: ")
        print(library.search_book(title))

    elif choice == "3":
        title = input("Enter book title: ")
        print(library.borrow_book(title))

    elif choice == "4":
        print("Goodbye!")
        break

    else:
        print("Invalid option!")
