using mini_library.Models;

namespace mini_library.Services
{
    public interface IBorrowService
    {
        IReadOnlyList<BorrowRecord> GetAllBorrowRecords();

        BorrowRecord? GetBorrowRecordById(int id);

        bool BorrowBook(int bookId, string borrowerName);

        bool ReturnBook(int borrowRecordId);
    }
}