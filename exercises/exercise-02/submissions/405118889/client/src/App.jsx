
import { useState } from "react";
import "./App.css";

function App() {
  const [directors, setDirectors] = useState([
    { id: 1, name: "Christopher Nolan", title: "Interstellar" },
    { id: 2, name: "Gus Van Sant", title: "Good Will Hunting" },
    { id: 3, name: "Christopher Nolan", title: "Inception" }
  ]);

  const [directorId, setDirectorId] = useState("");
  const [directorName, setDirectorName] = useState("");
  const [movieTitle, setMovieTitle] = useState("");

  const [message, setMessage] = useState("");

  const [showTopThree, setShowTopThree] = useState(false);

  const [searchTitle, setSearchTitle] = useState("");

  function addDirector(event) {
    event.preventDefault();

    const newDirector = {
      id: Number(directorId),
      name: directorName,
      title: movieTitle
    };

    setDirectors([...directors, newDirector]);

    setMessage("Director added successfully!");

    setDirectorId("");
    setDirectorName("");
    setMovieTitle("");
  }

  function getTopThree() {
    setShowTopThree(true);
  }

  function searchMovies(event) {
    event.preventDefault();

    if (!searchTitle.trim()) {
      setMessage("Please enter a movie title.");
      return;
    }

    setMessage("OMDb API connection will be added soon!");
  }

  return (
    <div className="container">

      <h1>Director Service 🎬</h1>

      <h2>All Directors</h2>

      <button onClick={getTopThree}>
        My Top Three Movies
      </button>

      <ul>
  {directors.map((director) => (
    <li key={director.id}>
      {director.name} - {director.title}
    </li>
        ))}
      </ul>

      <hr />

      <h2>Add Your Favorite</h2>

      <form onSubmit={addDirector}>

        <input
          type="number"
          placeholder="Director ID"
          value={directorId}
          onChange={(event) => setDirectorId(event.target.value)}
          required
        />

        <input
          type="text"
          placeholder="Director Name"
          value={directorName}
          onChange={(event) => setDirectorName(event.target.value)}
          required
        />

        <input
          type="text"
          placeholder="Movie Title"
          value={movieTitle}
          onChange={(event) => setMovieTitle(event.target.value)}
          required
        />

        <button type="submit">Add Director</button>

      </form>

      <p id="message">{message}</p>

      <hr />

      <h2>Search Movies (OMDb)</h2>

      <form onSubmit={searchMovies}>

        <input
          type="text"
          placeholder="Enter movie title"
          value={searchTitle}
          onChange={(event) => setSearchTitle(event.target.value)}
        />

        <button type="submit">Search</button>

      </form>

    </div>
  );
}

export default App;
