import React from "react";

export default class StatsPanel extends React.PureComponent {
  render() {
    const {
      total,
      completed,
      active,
      percentage
    } = this.props.stats;

    return (
      <section className="stats-grid">
        <div className="stat-card">
          <span>Total Tasks</span>
          <strong>{total}</strong>
        </div>

        <div className="stat-card">
          <span>Completed</span>
          <strong>{completed}</strong>
        </div>

        <div className="stat-card">
          <span>Active</span>
          <strong>{active}</strong>
        </div>

        <div className="stat-card">
          <span>Progress</span>
          <strong>{percentage}%</strong>
        </div>
      </section>
    );
  }
}