import React from "react";

export default class TaskForm extends React.Component {
  constructor(props) {
    super(props);

    this.state = {
      title: ""
    };
  }

  handleSubmit = (event) => {
    event.preventDefault();

    const title = this.state.title.trim();

    if (!title) return;

    this.props.onAdd(title);

    this.setState({
      title: ""
    });
  };

  render() {
    return (
      <form
        className="task-form"
        onSubmit={this.handleSubmit}
      >
        <input
          type="text"
          placeholder="What needs to be done?"
          value={this.state.title}
          onChange={event =>
            this.setState({ title: event.target.value })
          }
        />

        <button type="submit">
          + Add Task
        </button>
      </form>
    );
  }
}