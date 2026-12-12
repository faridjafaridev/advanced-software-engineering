export default class TaskMetrics {
  static calculate(tasks) {
    const total = tasks.length;

    const completed = tasks.filter(
      task => task.completed
    ).length;

    const active = total - completed;

    const percentage = total === 0
      ? 0
      : Math.round((completed / total) * 100);

    return {
      total,
      completed,
      active,
      percentage
    };
  }
}