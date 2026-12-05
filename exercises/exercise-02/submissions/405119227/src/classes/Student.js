// کلاس دانشجو: درس‌ها را مدیریت و معدل را محاسبه می‌کند.
export default class Student {
  constructor(name, studentNumber) {
    this.name = name;
    this.studentNumber = studentNumber;
    this.grades = [];
  }

  addGrade(grade) {
    this.grades.push(grade);
  }

  calculateAverage() {
    const totalUnits = this.grades.reduce((sum, grade) => sum + grade.units, 0);
    if (totalUnits === 0) return 0;

    const weightedSum = this.grades.reduce(
      (sum, grade) => sum + grade.score * grade.units,
      0
    );

    return weightedSum / totalUnits;
  }

  getStatus() {
    if (this.grades.length === 0) return "هنوز نمره‌ای ثبت نشده";
    return this.calculateAverage() >= 10 ? "قبول" : "نیازمند تلاش بیشتر";
  }
}