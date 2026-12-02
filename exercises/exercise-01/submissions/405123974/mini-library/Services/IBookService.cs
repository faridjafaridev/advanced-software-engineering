
using mini_library.Models;

namespace mini_library.Services
{
    public interface IBookService
    {
        IReadOnlyList<Book> GetAllBooks();

        Book? GetBookById(int id);

        bool AddBook(Book book);

        bool UpdateBook(int id, Book updatedBook);

        bool DeleteBook(int id);

        IReadOnlyList<Book> SearchBooks(string query);

        bool MarkAsBorrowed(int bookId);
        bool MarkAsReturned(int bookId);
    }
}
