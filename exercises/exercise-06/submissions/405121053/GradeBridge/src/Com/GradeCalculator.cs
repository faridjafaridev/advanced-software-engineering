using System.Runtime.InteropServices;
using GradeBridge.Core;

namespace GradeBridge.Com
{
    /// <summary>Thin COM wrapper; all logic lives in GradeBridge.Core.</summary>
    [ComVisible(true)]
    [Guid("E1F8C3D2-4A5B-4C8D-9E2F-3A4B5C6D7E8F")]
    [ProgId("GradeBridge.Calculator")]
    [ClassInterface(ClassInterfaceType.None)]
    public class GradeCalculator : IGradeCalculator
    {
        private readonly GradeBook _book = new GradeBook();

        public void AddCourse(string name, int units, double grade)
        {
            _book.Add(name, units, grade);
        }

        public double GetAverage()
        {
            return _book.GetAverage();
        }

        public string GetStatus()
        {
            return _book.GetStatus();
        }

        public void Clear()
        {
            _book.Clear();
        }
    }
}
