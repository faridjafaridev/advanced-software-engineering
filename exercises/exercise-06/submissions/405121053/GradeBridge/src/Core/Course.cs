using System;

namespace GradeBridge.Core
{
    /// <summary>A validated, immutable course result.</summary>
    public sealed class Course
    {
        public const double MinGrade = 0;
        public const double MaxGrade = 20;

        private readonly string _name;
        private readonly int _units;
        private readonly double _grade;

        public Course(string name, int units, double grade)
        {
            if (string.IsNullOrWhiteSpace(name))
                throw new ArgumentException("Course name cannot be empty.");
            if (units <= 0)
                throw new ArgumentException("Units must be greater than 0.");
            if (double.IsNaN(grade) || grade < MinGrade || grade > MaxGrade)
                throw new ArgumentException("Grade must be between 0 and 20.");

            _name = name;
            _units = units;
            _grade = grade;
        }

        public string Name { get { return _name; } }
        public int Units { get { return _units; } }
        public double Grade { get { return _grade; } }
    }
}
