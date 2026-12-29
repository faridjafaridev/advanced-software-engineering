
const MOVIE_URL = "http://localhost:8080";
const RESERVATION_URL = "http://localhost:4000";

const movieList = document.getElementById("movie-list");
const movieSelect = document.getElementById("movieId");
const showtimeSelect = document.getElementById("showtimeId");
const bookingForm = document.getElementById("booking-form");
const bookingResult = document.getElementById("booking-result");

let movies = [];

async function loadMovies() {
    try {
        const response = await fetch(`${MOVIE_URL}/api/movies`);

        if (!response.ok) {
            throw new Error("Could not load movies");
        }

        movies = await response.json();

        movieList.innerHTML = "";
        movieSelect.innerHTML = '<option value="">Select a movie</option>';

        movies.forEach(movie => {
            const card = document.createElement("div");
            card.className = "movie-card";

            card.innerHTML = `
                <h3>${movie.title}</h3>
                <p>Genre: ${movie.genre}</p>
                <p>Duration: ${movie.duration} minutes</p>
                <button class="main-button" type="button" data-id="${movie.id}">
                    Select Movie
                </button>
            `;

            movieList.appendChild(card);

            const option = document.createElement("option");
            option.value = movie.id;
            option.textContent = movie.title;

            movieSelect.appendChild(option);
        });

        movieList.querySelectorAll("button").forEach(button => {
            button.addEventListener("click", () => {
                movieSelect.value = button.dataset.id;
                loadShowtimes(button.dataset.id);

                document.getElementById("booking").scrollIntoView({
                    behavior: "smooth"
                });
            });
        });

    } catch (error) {
        movieList.textContent = "Could not connect to Movie Service.";
        console.error(error);
    }
}

async function loadShowtimes(movieId) {
    showtimeSelect.innerHTML = '<option value="">Loading...</option>';

    try {
        const response = await fetch(
            `${MOVIE_URL}/api/movies/${movieId}/showtimes`
        );

        if (!response.ok) {
            throw new Error("Could not load showtimes");
        }

        const showtimes = await response.json();

        showtimeSelect.innerHTML =
            '<option value="">Select a showtime</option>';

        showtimes.forEach(showtime => {
            const option = document.createElement("option");
            option.value = showtime.id;
            option.textContent = `${showtime.time} - ${showtime.capacity - showtime.reservedSeats} seats available`;

            showtimeSelect.appendChild(option);
        });

        if (showtimes.length === 0) {
            showtimeSelect.innerHTML =
                '<option value="">No showtimes available</option>';
        }

    } catch (error) {
        showtimeSelect.innerHTML =
            '<option value="">Could not load showtimes</option>';

        console.error(error);
    }
}

movieSelect.addEventListener("change", () => {
    if (movieSelect.value) {
        loadShowtimes(movieSelect.value);
    } else {
        showtimeSelect.innerHTML =
            '<option value="">Select a showtime</option>';
    }
});

bookingForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    bookingResult.textContent = "Processing your reservation...";

    const bookingData = {
        userId: Number(document.getElementById("userId").value),
        movieId: Number(movieSelect.value),
        showtimeId: Number(showtimeSelect.value),
        seatNumber: document.getElementById("seatNumber").value.trim()
    };

    try {
        const response = await fetch(
            `${RESERVATION_URL}/api/reservations`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(bookingData)
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.message || "Reservation failed");
        }

        bookingResult.textContent =
            `Success! Reservation ID: ${result.reservation.id} | Movie: ${result.reservation.movie} | Seat: ${result.reservation.seatNumber}`;

        await loadShowtimes(movieSelect.value);

        bookingForm.reset();
        movieSelect.value = bookingData.movieId;

    } catch (error) {
        bookingResult.textContent = error.message;
    }
});

loadMovies();