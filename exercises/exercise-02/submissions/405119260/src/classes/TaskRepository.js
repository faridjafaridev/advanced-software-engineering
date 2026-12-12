import Task from "./Task";

export default class TaskRepository {
  constructor(initialTasks = []) {
    this.tasks = initialTasks;
    this.listeners = new Set();
  }

  getAll() {
    return [...this.tasks];
  }

  subscribe(listener) {
    this.listeners.add(listener);

    return () => {
      this.listeners.delete(listener);
    };
  }

  notify() {
    this.listeners.forEach(listener => {
      listener(this.getAll());
    });
  }

  add(title) {
    const task = new Task(title);

    this.tasks = [...this.tasks, task];
    this.notify();
  }

  toggle(id) {
    this.tasks = this.tasks.map(task =>
      task.id === id
        ? {
            ...task,
            completed: !task.completed
          }
        : task
    );

    this.notify();
  }

  remove(id) {
    this.tasks = this.tasks.filter(
      task => task.id !== id
    );

    this.notify();
  }
}