using System.Runtime.InteropServices;

namespace GradeBridge.Com
{
    /// <summary>Public COM contract of the GPA calculator.</summary>
    [ComVisible(true)]
    [Guid("C9A8E2F1-0D5B-4A2E-9B8C-1D2E3F4A5B6C")]
    [InterfaceType(ComInterfaceType.InterfaceIsDual)]
    public interface IGradeCalculator
    {
        void AddCourse(string name, int units, double grade);
        double GetAverage();
        string GetStatus();
        void Clear();
    }
}
