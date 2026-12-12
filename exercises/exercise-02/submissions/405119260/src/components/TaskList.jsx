import React from "react";
import TaskItem from "./TaskItem";

export default class TaskList extends React.PureComponent {
  render() {
    const { tasks, onToggle, onDelete } = this.props;

    if (tasks.length === 0) {
      return (
        <p className="empty-message">
          No tasks found. Add a task to get started!
        </p>
      );
    }

    return (
      <div className="task-list">
        {tasks.map(task => (
          <TaskItem
            key={task.id}
            task={task}
            onToggle={onToggle}
            onDelete={onDelete}
          />
        ))}
      </div>
    );
  }
}