using System;
using System.Collections.Generic;

namespace GradeBridge.Core
{
    /// <summary>Holds courses and calculates the unit-weighted GPA.</summary>
    public sealed class GradeBook
    {
        public const double PassingAverage = 12;

        private readonly List<Course> _courses = new List<Course>();

        public void Add(string name, int units, double grade)
        {
            _courses.Add(new Course(name, units, grade));
        }

        public double GetAverage()
        {
            if (_courses.Count == 0)
                throw new InvalidOperationException("No courses have been added.");

            double weighted = 0;
            long units = 0;
            foreach (Course course in _courses)
            {
                weighted += course.Grade * course.Units;
                units += course.Units;
            }
            return weighted / units;
        }

        public string GetStatus()
        {
            // Rounding keeps floating-point noise (11.999999999999998) from failing a 12.
            return Math.Round(GetAverage(), 10) >= PassingAverage ? "Passed" : "Probation";
        }

        public void Clear()
        {
            _courses.Clear();
        }
    }
}
