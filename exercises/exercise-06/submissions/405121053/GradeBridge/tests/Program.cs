using System;
using GradeBridge.Com;

namespace GradeBridge.Tests
{
    internal static class Program
    {
        private static int _failures;

        private static int Main()
        {
            Check("Sample: average 16.57, Passed", delegate
            {
                IGradeCalculator c = Sample();
                return Math.Abs(c.GetAverage() - 16.57) < 0.01 && c.GetStatus() == "Passed";
            });
            Check("Boundary grade 0", delegate { return One(0).GetAverage() == 0 && One(0).GetStatus() == "Probation"; });
            Check("Boundary grade 20", delegate { return One(20).GetAverage() == 20; });
            Check("Grade 12 is Passed", delegate { return One(12).GetStatus() == "Passed"; });
            Check("Grade 11.99 is Probation", delegate { return One(11.99).GetStatus() == "Probation"; });
            Check("11.9 and 12.1 average to Passed", delegate
            {
                IGradeCalculator c = new GradeCalculator();
                c.AddCourse("A", 3, 11.9);
                c.AddCourse("B", 3, 12.1);
                return c.GetStatus() == "Passed";
            });

            Throws<ArgumentException>("Empty name rejected", delegate { new GradeCalculator().AddCourse("  ", 3, 15); });
            Throws<ArgumentException>("Units 0 rejected", delegate { new GradeCalculator().AddCourse("X", 0, 15); });
            Throws<ArgumentException>("Negative units rejected", delegate { new GradeCalculator().AddCourse("X", -1, 15); });
            Throws<ArgumentException>("Grade below 0 rejected", delegate { One(-0.5); });
            Throws<ArgumentException>("Grade above 20 rejected", delegate { One(20.5); });
            Throws<ArgumentException>("NaN grade rejected", delegate { One(double.NaN); });
            Throws<InvalidOperationException>("Average with no courses", delegate { new GradeCalculator().GetAverage(); });
            Throws<InvalidOperationException>("Status with no courses", delegate { new GradeCalculator().GetStatus(); });
            Throws<InvalidOperationException>("Clear removes courses", delegate
            {
                IGradeCalculator c = Sample();
                c.Clear();
                c.GetAverage();
            });

            Console.WriteLine();
            Console.WriteLine(_failures == 0 ? "ALL TESTS PASSED" : _failures + " TEST(S) FAILED");
            return _failures == 0 ? 0 : 1;
        }

        private static IGradeCalculator Sample()
        {
            IGradeCalculator c = new GradeCalculator();
            c.AddCourse("Math", 3, 18);
            c.AddCourse("Physics", 3, 14);
            c.AddCourse("Lab", 1, 20);
            return c;
        }

        private static IGradeCalculator One(double grade)
        {
            IGradeCalculator c = new GradeCalculator();
            c.AddCourse("Course", 3, grade);
            return c;
        }

        private static void Check(string name, Func<bool> test)
        {
            try { Report(name, test()); }
            catch (Exception ex) { Report(name + " (" + ex.Message + ")", false); }
        }

        private static void Throws<T>(string name, Action action) where T : Exception
        {
            try { action(); Report(name, false); }
            catch (T) { Report(name, true); }
            catch (Exception ex) { Report(name + " (" + ex.GetType().Name + ")", false); }
        }

        private static void Report(string name, bool passed)
        {
            if (!passed) _failures++;
            Console.WriteLine("[{0}] {1}", passed ? "PASS" : "FAIL", name);
        }
    }
}
