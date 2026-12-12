import React from "react";

import TaskRepository from "./classes/TaskRepository";
import TaskFilter from "./classes/TaskFilter";
import TaskMetrics from "./classes/TaskMetrics";

import TaskForm from "./components/TaskForm";
import TaskList from "./components/TaskList";
import StatsPanel from "./components/StatsPanel";

import "./App.css";

export default class App extends React.Component {
  constructor(props) {
    super(props);

    this.repository = new TaskRepository([
      { id: "1", title: "Eating breakfast at 7:00 a.m.", completed: true },
      { id: "2", title: " Exercising at 9:00 a.m.", completed: false },
      { id: "3", title: "Learning English at 11:00 a.m.", completed: false }
    ]);

    this.state = {
      tasks: this.repository.getAll(),
      filter: "all"
    };
  }

  componentDidMount() {
    this.unsubscribe = this.repository.subscribe(
      tasks => this.setState({ tasks })
    );
  }

  componentWillUnmount() {
    this.unsubscribe?.();
  }

  addTask = (title) => {
    this.repository.add(title);
  };

  toggleTask = (id) => {
    this.repository.toggle(id);
  };

  deleteTask = (id) => {
    this.repository.remove(id);
  };

  setFilter = (filter) => {
    this.setState({ filter });
  };

  render() {
    const { tasks, filter } = this.state;

    const filteredTasks = TaskFilter.apply(
      tasks,
      filter
    );

    const stats = TaskMetrics.calculate(tasks);

    return (
      <main className="dashboard">
        <header className="dashboard-header">
          <div>
            <p className="eyebrow">PRODUCTIVITY WORKSPACE</p>
            <h1>Task Dashboard</h1>
            <p>Organize your work and track your progress.</p>
          </div>
        </header>

        <StatsPanel stats={stats} />

        <TaskForm onAdd={this.addTask} />

        <section className="task-section">
          <div className="section-heading">
            <h2>Your Tasks</h2>

            <div className="filters">
              {["all", "active", "completed"].map(item => (
                <button
                  key={item}
                  className={filter === item ? "selected" : ""}
                  onClick={() => this.setFilter(item)}
                >
                  {item}
                </button>
              ))}
            </div>
          </div>

          <TaskList
            tasks={filteredTasks}
            onToggle={this.toggleTask}
            onDelete={this.deleteTask}
          />
        </section>
      </main>
    );
  }
}