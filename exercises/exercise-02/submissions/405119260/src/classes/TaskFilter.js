export default class TaskFilter {
  static apply(tasks, filter) {
    switch (filter) {
      case "completed":
        return tasks.filter(
          task => task.completed
        );

      case "active":
        return tasks.filter(
          task => !task.completed
        );

      default:
        return tasks;
    }
  }
}