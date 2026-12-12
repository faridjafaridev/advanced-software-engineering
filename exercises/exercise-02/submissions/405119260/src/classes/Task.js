export default class Task {
  constructor(title, completed = false) {
    this.id = crypto.randomUUID();
    this.title = title;
    this.completed = completed;
  }

  toggle() {
    return new Task(
      this.title,
      !this.completed
    );
  }
}