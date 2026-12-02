using System.ComponentModel.DataAnnotations;

namespace mini_library.Models.ViewModels
{
    public class EditBookViewModel
    {
        public int Id { get; set; }

        [Required(ErrorMessage = "عنوان اجباری میباشد.")]
        [StringLength(150)]
        public string Title { get; set; } = string.Empty;

        [Required(ErrorMessage = "نویسنده اجباری میباشد.")]
        [StringLength(100)]
        public string Author { get; set; } = string.Empty;

        [Required(ErrorMessage = "دسته‌بندی اجباری میباشد.")]
        [StringLength(50)]
        public string Category { get; set; } = string.Empty;
    }
}