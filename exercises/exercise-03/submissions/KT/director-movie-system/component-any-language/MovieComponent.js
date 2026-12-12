
class MovieComponent {
    constructor() {
        this.movies = [];
    }

    addMovie(title, director) {
        const movie = {
            title: title,
            director: director
        };

        this.movies.push(movie);
    }

    getAllMovies() {
        return this.movies;
    }

    findMovie(title) {
        return this.movies.find(
            movie => movie.title.toLowerCase() === title.toLowerCase()
        );
    }
}

module.exports = MovieComponent;
