using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.Rendering;
using mini_library.Models.ViewModels;
using mini_library.Services;

namespace mini_library.Controllers
{
    public class BorrowsController(
        IBorrowService borrowService,
        IBookService bookService) : Controller
    {
        private readonly IBorrowService _borrowService = borrowService;
        private readonly IBookService _bookService = bookService;

        #region Index
        [HttpGet]
        public IActionResult Index()
        {
            var records = _borrowService.GetAllBorrowRecords();

            var model = records.Select(record =>
            {
                var book = _bookService.GetBookById(record.BookId);

                return new BorrowRecordViewModel
                {
                    Id = record.Id,
                    BookId = record.BookId,
                    BookTitle = book?.Title ?? "کتاب حذف شده",
                    BorrowerName = record.BorrowerName,
                    BorrowDate = record.BorrowDate,
                    ReturnDate = record.ReturnDate,
                    IsReturned = record.IsReturned
                };
            }).OrderBy(x => x.IsReturned).ToList();

            return View(model);
        }
        #endregion

        #region Load available
        private void LoadAvailableBooks()
        {
            var books = _bookService
                .GetAllBooks()
                .Where(book => book.IsAvailable);

            ViewBag.AvailableBooks = books.Select(book =>
                new SelectListItem
                {
                    Value = book.Id.ToString(),
                    Text = $"{book.Title} - {book.Author}"
                }).ToList();
        }
        #endregion

        #region Create
        [HttpGet]
        public IActionResult Create()
        {
            LoadAvailableBooks();

            return View(new BorrowBookViewModel());
        }

        [HttpPost]
        [ValidateAntiForgeryToken]
        public IActionResult Create(BorrowBookViewModel model)
        {
            if (!ModelState.IsValid)
            {
                LoadAvailableBooks();
                return View(model);
            }

            bool result = _borrowService.BorrowBook(
                model.BookId!.Value,
                model.BorrowerName
            );

            if (!result)
            {
                ModelState.AddModelError(
                    string.Empty,
                    "خطا در امانت کتاب. شاید این کتاب دیگر در دسترس نباشد."
                );

                LoadAvailableBooks();
                return View(model);
            }

            TempData["Success"] = "کتاب با موفقیت امانت گرفته شد.";

            return RedirectToAction(nameof(Index));
        }
        #endregion

        #region Return
        [HttpPost]
        [ValidateAntiForgeryToken]
        public IActionResult Return(int id)
        {
            bool result = _borrowService.ReturnBook(id);

            if (!result)
            {
                TempData["Error"] = "خطا در برگشت کتاب.";
                return RedirectToAction(nameof(Index));
            }

            TempData["Success"] = "برگشت کتاب موفقیت آمیز بود.";

            return RedirectToAction(nameof(Index));
        }
        #endregion
    }
}