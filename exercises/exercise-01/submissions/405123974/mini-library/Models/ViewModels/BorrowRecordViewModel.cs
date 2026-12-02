namespace mini_library.Models.ViewModels
{
    public class BorrowRecordViewModel
    {
        public int Id { get; set; }

        public int BookId { get; set; }

        public string BookTitle { get; set; } = string.Empty;

        public string BorrowerName { get; set; } = string.Empty;

        public DateTime BorrowDate { get; set; }

        public DateTime? ReturnDate { get; set; }

        public bool IsReturned { get; set; }
    }
}