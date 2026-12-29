
const express = require("express");
const soap = require("soap");
const fs = require("fs");
const cors = require("cors");

const app = express();

app.use(cors());
app.use(express.json());

const movies = [
    {
        id: 101,
        title: "Interstellar",
        genre: "Science Fiction",
        duration: 169
    },
    {
        id: 102,
        title: "Inception",
        genre: "Science Fiction",
        duration: 148
    },
    {
        id: 103,
        title: "Avatar",
        genre: "Adventure",
        duration: 162
    }
];


const showtimes = [
    {
        id: 20,
        movieId: 101,
        time: "18:00",
        capacity: 100,
        reservedSeats: 10
    },
    {
        id: 21,
        movieId: 102,
        time: "20:00",
        capacity: 80,
        reservedSeats: 15
    },
    {
        id: 22,
        movieId: 103,
        time: "21:00",
        capacity: 120,
        reservedSeats: 20
    }
];


const movieService = {

    MovieService: {

        MovieServicePort: {

            GetMovie(args) {
                const movie = movies.find(
                    m => m.id === Number(args.movieId)
                );

                if (!movie) {
                    return {
                        title: "Movie not found",
                        genre: "",
                        duration: 0
                    };
                }

                return {
                    title: movie.title,
                    genre: movie.genre,
                    duration: movie.duration
                };
            },


            GetShowtimes(args) {
                const result = showtimes
                    .filter(s => s.movieId === Number(args.movieId))
                    .map(s => s.time);

                return {
                    showtime: result
                };
            },

            CheckAvailability(args) {
                const showtime = showtimes.find(
                    s => s.id === Number(args.showtimeId)
                );

                if (!showtime) {
                    return {
                        availableSeats: 0,
                        available: false
                    };
                }

                const availableSeats =
                    showtime.capacity - showtime.reservedSeats;

                return {
                    availableSeats,
                    available: availableSeats > 0
                };
            }
        }
    }
};


app.get("/api/movies", (req, res) => {
    res.json(movies);
});


app.get("/api/movies/:id/showtimes", (req, res) => {
    const result = showtimes.filter(
        s => s.movieId === Number(req.params.id)
    );

    res.json(result);
});



app.post("/api/showtimes/:id/reserve", (req, res) => {
    const showtime = showtimes.find(
        s => s.id === Number(req.params.id)
    );

    if (!showtime) {
        return res.status(404).json({
            message: "Showtime not found"
        });
    }

    const availableSeats = showtime.capacity - showtime.reservedSeats;

    if (availableSeats < 1) {
        return res.status(409).json({
            message: "No available seats"
        });
    }

    showtime.reservedSeats += 1;

    res.json({
        message: "Seat reserved successfully",
        availableSeats: showtime.capacity - showtime.reservedSeats
    });
});


const wsdl = fs.readFileSync(
    "movie-service.wsdl",
    "utf8"
);

const server = app.listen(8080, () => {
    console.log("Movie Service running on port 8080");
});

soap.listen(
    server,
    "/movie-service",
    movieService,
    wsdl
);

console.log("SOAP Service is ready!");
