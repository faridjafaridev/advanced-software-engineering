
require("dotenv").config();

const express = require("express");
const directorService = require("./director");

const app = express();

app.use(express.json());
app.use(express.static("public"));

const OMDB_API_KEY = process.env.OMDB_API_KEY;
const OMDB_URL = "https://www.omdbapi.com/";


app.get("/directors", (req, res) => {
    res.json(directorService.getAllDirectors());
});

app.get("/directors/search/:name", (req, res) => {
    const result = directorService.getDirectorByName(req.params.name);

    if (!result) {
        return res.status(404).json({
            message: "Director not found"
        });
    }

    res.json(result);
});

app.post("/directors", (req, res) => {
    const { id, name, title } = req.body;

    const result = directorService.addDirector(id, name, title);

    res.json({ message: result });
});

app.get("/api/movies/search", async (req, res) => {
    try {
        const title = req.query.title;

        if (!title) {
            return res.status(400).json({
                message: "Please enter a movie title"
            });
        }

        if (!OMDB_API_KEY) {
            return res.status(500).json({
                message: "OMDb API key is missing"
            });
        }

        const url =
            `${OMDB_URL}?apikey=${OMDB_API_KEY}&s=${encodeURIComponent(title)}&type=movie`;

        const response = await fetch(url);
        const data = await response.json();

        if (data.Response === "False") {
            return res.status(404).json({
                message: data.Error
            });
        }

        res.json(data.Search);

    } catch (error) {
        console.error(error);

        res.status(500).json({
            message: "Could not connect to OMDb"
        });
    }
});


app.get("/api/movies/:imdbID", async (req, res) => {
    try {
        const imdbID = req.params.imdbID;

        const url =
            `${OMDB_URL}?apikey=${OMDB_API_KEY}&i=${encodeURIComponent(imdbID)}`;

        const response = await fetch(url);
        const data = await response.json();

        if (data.Response === "False") {
            return res.status(404).json({
                message: data.Error
            });
        }

        res.json(data);

    } catch (error) {
        console.error(error);

        res.status(500).json({
            message: "Could not get movie details"
        });
    }
});

const PORT = process.env.PORT || 3000;

app.listen(PORT, () => {
    console.log(`Server is running on port ${PORT}`);
});
