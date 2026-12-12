import React from "react";

export default class TaskItem extends React.Component {
  render() {
    const { task, onToggle, onDelete } = this.props;

    return (
      <article className="task-item">
        <label className="task-label">
          <input
            type="checkbox"
            checked={task.completed}
            onChange={() => onToggle(task.id)}
          />

          <span className={task.completed ? "done" : ""}>
            {task.title}
          </span>
        </label>

        <button
          className="delete-button"
          onClick={() => onDelete(task.id)}
          aria-label={`Delete ${task.title}`}
        >
          Delete
        </button>
      </article>
    );
  }
}