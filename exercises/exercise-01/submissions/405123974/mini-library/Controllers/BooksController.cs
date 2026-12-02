using Microsoft.AspNetCore.Mvc;
using mini_library.Models;
using mini_library.Models.ViewModels;
using mini_library.Services;

namespace mini_library.Controllers
{
    public class BooksController(IBookService bookService) : Controller
    {
        private readonly IBookService _bookService = bookService;


        #region Index
        public IActionResult Index()
        {
            var books = _bookService.GetAllBooks();

            return View(books);
        }
        #endregion

        #region Create
        [HttpGet]
        public IActionResult Create()
        {
            return View();
        }

        [HttpPost]
        [ValidateAntiForgeryToken]
        public IActionResult Create(CreateBookViewModel model)
        {
            if (!ModelState.IsValid)
                return View(model);

            var book = new Book
            {
                Title = model.Title,
                Author = model.Author,
                Category = model.Category
            };

            bool result = _bookService.AddBook(book);

            if (!result)
            {
                ModelState.AddModelError(
                    string.Empty,
                    "خطا در افزودن کتاب.");

                return View(model);
            }

            return RedirectToAction(nameof(Index));
        }
        #endregion

        #region Edit
        [HttpGet]
        public IActionResult Edit(int id)
        {
            var book = _bookService.GetBookById(id);

            if (book == null)
                return NotFound();

            var model = new EditBookViewModel
            {
                Id = book.Id,
                Title = book.Title,
                Author = book.Author,
                Category = book.Category
            };

            return View(model);
        }

        [HttpPost]
        [ValidateAntiForgeryToken]
        public IActionResult Edit(int id, EditBookViewModel model)
        {
            if (id != model.Id)
                return BadRequest();

            if (!ModelState.IsValid)
                return View(model);

            var updatedBook = new Book
            {
                Title = model.Title,
                Author = model.Author,
                Category = model.Category
            };

            bool result = _bookService.UpdateBook(id, updatedBook);

            if (!result)
            {
                ModelState.AddModelError(
                    string.Empty,
                    "خطا در ویرایش کتاب.");

                return View(model);
            }

            return RedirectToAction(nameof(Index));
        }
        #endregion

        #region Delete
        [HttpGet]
        public IActionResult Delete(int id)
        {
            var book = _bookService.GetBookById(id);

            if (book == null)
                return NotFound();

            return View(book);
        }

        [HttpPost]
        [ValidateAntiForgeryToken]
        public IActionResult DeleteConfirmed(int id)
        {
            bool result = _bookService.DeleteBook(id);

            if (!result)
            {
                TempData["Error"] = "خطا در حذف کتاب.";
                return RedirectToAction(nameof(Index));
            }

            TempData["Success"] = "کتاب با موفقیت حذف شد.";

            return RedirectToAction(nameof(Index));
        }
        #endregion
    }
}
