
const MOVIE_URL = "http://127.0.0.1:8000";
const DIRECTOR_URL = "http://localhost:3000";


document.getElementById("loadMovies").addEventListener("click", async () => {
    const response = await fetch(`${MOVIE_URL}/movies`);
    const movies = await response.json();

    const movieList = document.getElementById("movieList");

    movieList.innerHTML = "";

    movies.forEach(movie => {
        movieList.innerHTML += `<p>${movie.title} - ${movie.director}</p>`;
    });
});


document.getElementById("loadDirectors").addEventListener("click", async () => {
    const response = await fetch(`${DIRECTOR_URL}/directors`);
    const directors = await response.json();

    const directorList = document.getElementById("directorList");

    directorList.innerHTML = "";

    directors.forEach(director => {
        directorList.innerHTML += `<p>${director.name}</p>`;
    });
});


document.getElementById("searchMovie").addEventListener("click", async () => {
    const title = document.getElementById("movieTitle").value;

    const response = await fetch(
        `${MOVIE_URL}/movies/search/${encodeURIComponent(title)}`
    );

    const movie = await response.json();

    const movieResult = document.getElementById("movieResult");

    if (movie.title) {
        movieResult.innerHTML = `<p>${movie.title} - ${movie.director}</p>`;
    } else {
        movieResult.innerHTML = "<p>Movie not found</p>";
    }
});


document.getElementById("searchDirector").addEventListener("click", async () => {
    const name = document.getElementById("directorName").value;

    const response = await fetch(
        `${MOVIE_URL}/movies/by-director/${encodeURIComponent(name)}`
    );

    const result = await response.json();

    const directorMovies = document.getElementById("directorMovies");

    if (response.ok) {
        directorMovies.innerHTML = `<h3>${result.director.name}</h3>`;

        result.movies.forEach(movie => {
            directorMovies.innerHTML += `<p>${movie.title}</p>`;
        });
    } else {
        directorMovies.innerHTML = "<p>Director not found</p>";
    }
});