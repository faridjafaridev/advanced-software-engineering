using System.ComponentModel.DataAnnotations;
using Microsoft.AspNetCore.Mvc.Rendering;

namespace mini_library.Models.ViewModels
{
    public class BorrowBookViewModel
    {
        [Required(ErrorMessage = "لطفا کتاب را انتخاب کنید.")]
        public int? BookId { get; set; }

        [Required(ErrorMessage = "نام قرض‌گیرنده الزامی است.")]
        [StringLength(100)]
        public string BorrowerName { get; set; } = string.Empty;

        public IEnumerable<SelectListItem> AvailableBooks { get; set; }
            = [];
    }
}