using mini_library.Data;
using mini_library.Models;

namespace mini_library.Services
{
    public class BorrowService(
        LibraryStore store,
        IBookService bookService) : IBorrowService
    {
        private readonly LibraryStore _store = store;
        private readonly IBookService _bookService = bookService;


        #region Methods
        public IReadOnlyList<BorrowRecord> GetAllBorrowRecords()
        {
            return _store.BorrowRecords;
        }

        public BorrowRecord? GetBorrowRecordById(int id)
        {
            return _store.GetBorrowRecordById(id);
        }

        public bool BorrowBook(int bookId, string borrowerName)
        {
            if (string.IsNullOrWhiteSpace(borrowerName))
                return false;

            var book = _bookService.GetBookById(bookId);

            if (book == null || !book.IsAvailable)
                return false;

            #region Get the last ID
            int newId = _store.BorrowRecords.Count == 0
                   ? 1
                   : _store.BorrowRecords.Max(b => b.Id) + 1;
            #endregion

            var record = new BorrowRecord
            {
                Id = newId,
                BookId = bookId,
                BorrowerName = borrowerName,
                BorrowDate = DateTime.Now,
                ReturnDate = null,
                IsReturned = false
            };

            _store.AddBorrowRecord(record);
            _bookService.MarkAsBorrowed(bookId);

            return true;
        }

        public bool ReturnBook(int borrowRecordId)
        {
            var existingBorrow = _store.GetBorrowRecordById(borrowRecordId);

            if (existingBorrow == null || existingBorrow.IsReturned)
                return false;

            var existingBook = _bookService.GetBookById(existingBorrow.BookId);

            if (existingBook == null)
                return false;

            #region Mark book returned
            if (!_bookService.MarkAsReturned(existingBorrow.BookId))
                return false;
            #endregion

            existingBorrow.ReturnDate = DateTime.Now;
            existingBorrow.IsReturned = true;

            return true;
        }
        #endregion
    }
}
