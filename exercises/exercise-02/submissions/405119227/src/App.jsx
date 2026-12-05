import { useMemo, useState } from "react";
import Student from "./classes/Student";
import Grade from "./classes/Grade";

export default function App() {
  const [studentName, setStudentName] = useState("نیما");
  const [studentNumber, setStudentNumber] = useState("405119227");
  const [courseName, setCourseName] = useState("");
  const [score, setScore] = useState("");
  const [units, setUnits] = useState("3");
  const [grades, setGrades] = useState([
    new Grade("برنامه‌نویسی", 18, 3),
    new Grade("ریاضی", 14, 2),
    new Grade("پایگاه داده", 16, 3)
  ]);
  const [error, setError] = useState("");

  const student = useMemo(() => {
    const currentStudent = new Student(studentName, studentNumber);
    grades.forEach((grade) => currentStudent.addGrade(grade));
    return currentStudent;
  }, [studentName, studentNumber, grades]);

  function handleAddGrade(event) {
    event.preventDefault();
    const numericScore = Number(score);
    const numericUnits = Number(units);

    if (!courseName.trim()) {
      setError("نام درس را وارد کن.");
      return;
    }
    if (score === "" || numericScore < 0 || numericScore > 20) {
      setError("نمره باید بین ۰ تا ۲۰ باشد.");
      return;
    }
    if (!Number.isInteger(numericUnits) || numericUnits < 1 || numericUnits > 6) {
      setError("تعداد واحد باید عددی بین ۱ تا ۶ باشد.");
      return;
    }

    setGrades((current) => [...current, new Grade(courseName.trim(), numericScore, numericUnits)]);
    setCourseName("");
    setScore("");
    setUnits("3");
    setError("");
  }

  function removeGrade(index) {
    setGrades((current) => current.filter((_, itemIndex) => itemIndex !== index));
  }

  const average = student.calculateAverage();

  return (
    <main className="page">
      <section className="app-card">
        <header className="header">
          <div className="icon">🎓</div>
          <div>
            <p className="eyebrow">پروژه ساده React</p>
            <h1>محاسبه معدل دانشجو</h1>
            <p className="subtitle">نمره‌ها و واحدهای درسی را وارد کن و معدل را ببین.</p>
          </div>
        </header>

        <section className="student-box">
          <h2>اطلاعات دانشجو</h2>
          <div className="student-fields">
            <label>
              نام دانشجو
              <input value={studentName} onChange={(e) => setStudentName(e.target.value)} />
            </label>
            <label>
              شماره دانشجویی
              <input value={studentNumber} onChange={(e) => setStudentNumber(e.target.value)} />
            </label>
          </div>
        </section>

        <section className="form-section">
          <h2>افزودن درس</h2>
          <form onSubmit={handleAddGrade}>
            <div className="form-fields">
              <label>
                نام درس
                <input
                  value={courseName}
                  onChange={(e) => setCourseName(e.target.value)}
                  placeholder="مثلاً ساختمان داده"
                />
              </label>
              <label>
                نمره (از ۲۰)
                <input
                  type="number"
                  min="0"
                  max="20"
                  step="0.25"
                  value={score}
                  onChange={(e) => setScore(e.target.value)}
                  placeholder="مثلاً ۱۷"
                />
              </label>
              <label>
                تعداد واحد
                <select value={units} onChange={(e) => setUnits(e.target.value)}>
                  {[1, 2, 3, 4, 5, 6].map((unit) => (
                    <option key={unit} value={unit}>{unit} واحد</option>
                  ))}
                </select>
              </label>
              <button className="add-button" type="submit">+ افزودن درس</button>
            </div>
            {error && <p className="error">{error}</p>}
          </form>
        </section>

        <section className="grades-section">
          <div className="section-title">
            <h2>لیست نمرات</h2>
            <span>{grades.length} درس</span>
          </div>
          {grades.length === 0 ? (
            <p className="empty">هنوز درسی اضافه نشده است.</p>
          ) : (
            <div className="table-wrap">
              <table>
                <thead>
                  <tr><th>نام درس</th><th>نمره</th><th>واحد</th><th>حذف</th></tr>
                </thead>
                <tbody>
                  {grades.map((grade, index) => (
                    <tr key={`${grade.courseName}-${index}`}>
                      <td>{grade.courseName}</td>
                      <td>{grade.score.toLocaleString("fa-IR")}</td>
                      <td>{grade.units.toLocaleString("fa-IR")}</td>
                      <td>
                        <button className="remove-button" onClick={() => removeGrade(index)} aria-label="حذف درس">حذف</button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>

        <section className="result">
          <div>
            <p className="result-label">معدل کل (وزنی)</p>
            <strong>{average.toFixed(2)}</strong>
            <p className="status">وضعیت: {student.getStatus()}</p>
          </div>
          <div className="result-icon">📊</div>
        </section>
        <p className="note">معدل بر اساس مجموعِ (نمره × تعداد واحد) تقسیم بر مجموع واحدها محاسبه می‌شود.</p>
      </section>
      <footer>ساخته‌شده با React و JavaScript</footer>
    </main>
  );
}
