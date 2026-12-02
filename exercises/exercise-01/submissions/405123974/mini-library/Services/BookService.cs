
using mini_library.Data;
using mini_library.Models;

namespace mini_library.Services
{
    public class BookService(LibraryStore store) : IBookService
    {
        private readonly LibraryStore _store = store;


        #region Methods
        public IReadOnlyList<Book> GetAllBooks()
        {
            return _store.Books;
        }

        public Book? GetBookById(int id)
        {
            return _store.GetBookById(id);
        }

        public IReadOnlyList<Book> SearchBooks(string query)
        {
            if (string.IsNullOrWhiteSpace(query))
                return _store.Books;

            return [.. _store.Books
                .Where(book =>
                    book.Title.Contains(query, StringComparison.OrdinalIgnoreCase) ||
                    book.Author.Contains(query, StringComparison.OrdinalIgnoreCase) ||
                    book.Category.Contains(query, StringComparison.OrdinalIgnoreCase))];
        }

        public bool AddBook(Book book)
        {
            if (string.IsNullOrWhiteSpace(book.Title) || string.IsNullOrWhiteSpace(book.Author) || string.IsNullOrWhiteSpace(book.Category))
                return false;

            #region Get the last ID
            int newId = _store.Books.Count == 0
                   ? 1
                   : _store.Books.Max(b => b.Id) + 1;
            #endregion

            book.Id = newId;
            book.IsAvailable = true;

            _store.AddBook(book);

            return true;
        }

        public bool UpdateBook(int id, Book updatedBook)
        {
            var existingBook = _store.GetBookById(id);

            if (existingBook == null)
                return false;

            if (string.IsNullOrWhiteSpace(updatedBook.Title) || string.IsNullOrWhiteSpace(updatedBook.Author) || string.IsNullOrWhiteSpace(updatedBook.Category))
                return false;

            #region Updating existing book
            existingBook.Title = updatedBook.Title;
            existingBook.Author = updatedBook.Author;
            existingBook.Category = updatedBook.Category;
            #endregion

            return true;
        }

        public bool DeleteBook(int id)
        {
            var existingBook = _store.GetBookById(id);

            if (existingBook == null)
                return false;

            if (!existingBook.IsAvailable)
                return false;

            return _store.RemoveBook(id);
        }

        public bool MarkAsBorrowed(int bookId)
        {
            var book = _store.GetBookById(bookId);

            if (book == null || !book.IsAvailable)
                return false;

            book.IsAvailable = false;

            return true;
        }

        public bool MarkAsReturned(int bookId)
        {
            var book = _store.GetBookById(bookId);

            if (book == null || book.IsAvailable)
                return false;

            book.IsAvailable = true;

            return true;
        }
        #endregion
    }
}