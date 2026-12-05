// کلاس نمره: اطلاعات هر درس را نگهداری می‌کند.
export default class Grade {
  constructor(courseName, score, units) {
    this.courseName = courseName;
    this.score = Number(score);
    this.units = Number(units);
  }
}
