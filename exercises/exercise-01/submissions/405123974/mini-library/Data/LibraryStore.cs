using mini_library.Models;

namespace mini_library.Data
{
    public class LibraryStore
    {
        #region Variables
        private readonly List<Book> _books = [];
        private readonly List<BorrowRecord> _borrowRecords = [];

        public IReadOnlyList<Book> Books => _books;

        public IReadOnlyList<BorrowRecord> BorrowRecords => _borrowRecords;
        #endregion

        #region Constructor
        public LibraryStore()
        {
            _books.AddRange([
                new Book
                {
                    Id = 1,
                    Title = "Clean Code",
                    Author = "Robert C. Martin",
                    Category = "Programming",
                    IsAvailable = true
                },

                new Book
                {
                    Id = 2,
                    Title = "The Pragmatic Programmer",
                    Author = "Andrew Hunt",
                    Category = "Programming",
                    IsAvailable = true
                },

                new Book
                {
                    Id = 3,
                    Title = "1984",
                    Author = "George Orwell",
                    Category = "Novel",
                    IsAvailable = true
                }
            ]);
        }
        #endregion

        #region Methods
        public void AddBook(Book book)
        {
            _books.Add(book);
        }

        public Book? GetBookById(int id)
        {
            return _books.FirstOrDefault(book => book.Id == id);
        }

        public bool RemoveBook(int id)
        {
            var book = GetBookById(id);

            if (book == null)
                return false;

            return _books.Remove(book);
        }

        public void AddBorrowRecord(BorrowRecord record)
        {
            _borrowRecords.Add(record);
        }

        public BorrowRecord? GetBorrowRecordById(int id)
        {
            return _borrowRecords.FirstOrDefault(record => record.Id == id);
        }
        #endregion
    }
}