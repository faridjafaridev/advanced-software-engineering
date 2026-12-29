
const express = require("express");
const cors = require("cors");
const axios = require("axios");
const soap = require("soap");

const app = express();

app.use(cors());
app.use(express.json());

const reservations = [];

const USER_SERVICE_URL = "http://localhost:3000";
const MOVIE_SERVICE_URL = "http://localhost:8080";

app.get("/api/reservations", (req, res) => {
    res.json(reservations);
});

app.get("/api/reservations/:id", (req, res) => {
    const reservation = reservations.find(
        r => r.id === Number(req.params.id)
    );

    if (!reservation) {
        return res.status(404).json({
            message: "Reservation not found"
        });
    }

    res.json(reservation);
});

app.post("/api/reservations", async (req, res) => {
    try {
        const { userId, movieId, showtimeId, seatNumber } = req.body;

        if (!userId || !movieId || !showtimeId || !seatNumber) {
            return res.status(400).json({
                message: "All fields are required"
            });
        }

        const userResponse = await axios.get(
            `${USER_SERVICE_URL}/api/users/${userId}`
        );

        const client = await soap.createClientAsync(
            `${MOVIE_SERVICE_URL}/movie-service?wsdl`
        );

        const movieResult = await client.GetMovieAsync({
            movieId
        });

        const movie = movieResult[0];

        if (!movie || !movie.title || movie.title === "Movie not found") {
            return res.status(404).json({
                message: "Movie not found"
            });
        }

        const availabilityResult = await client.CheckAvailabilityAsync({
            showtimeId
        });

        const availability = availabilityResult[0];

        if (
            availability.available === false ||
            Number(availability.availableSeats) < 1
        ) {
            return res.status(409).json({
                message: "No available seats"
            });
        }

        const reserveResponse = await axios.post(
            `${MOVIE_SERVICE_URL}/api/showtimes/${showtimeId}/reserve`
        );

        const newReservation = {
            id: reservations.length + 1,
            user: userResponse.data,
            movie: movie.title,
            showtimeId: Number(showtimeId),
            seatNumber,
            status: "Confirmed",
            paymentStatus: "Simulated payment successful"
        };

        reservations.push(newReservation);

        res.status(201).json({
            message: "Reservation created successfully",
            reservation: newReservation,
            availableSeats: reserveResponse.data.availableSeats
        });

    } catch (error) {
        if (error.response) {
            return res.status(error.response.status).json(
                error.response.data
            );
        }

        console.error(error.message);

        res.status(500).json({
            message: "Reservation failed. Check whether all services are running."
        });
    }
});

app.delete("/api/reservations/:id", (req, res) => {
    const reservation = reservations.find(
        r => r.id === Number(req.params.id)
    );

    if (!reservation) {
        return res.status(404).json({
            message: "Reservation not found"
        });
    }

    if (reservation.status === "Cancelled") {
        return res.status(400).json({
            message: "Reservation is already cancelled"
        });
    }

    reservation.status = "Cancelled";

    res.json({
        message: "Reservation cancelled successfully",
        reservation
    });
});

app.listen(4000, () => {
    console.log("Reservation Service running on port 4000");
});
