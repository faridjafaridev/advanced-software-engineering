
const express = require("express");
const path = require("path");

const app = express();
app.use(express.json());

// نمایش فایل‌های Frontend
app.use(express.static(path.join(__dirname, "../frontend")));

const directors = [
    { id: 1, name: "Christopher Nolan" },
    { id: 2, name: "Gus Van Sant" },
    { id: 3, name: "Steven Spielberg" }
];

app.get("/directors", (req, res) => {
    res.json(directors);
});

app.get("/directors/search/:name", (req, res) => {
    const name = req.params.name;

    const director = directors.find(
        d => d.name.toLowerCase() === name.toLowerCase()
    );

    if (director) {
        res.json(director);
    } else {
        res.status(404).json({ message: "Director not found" });
    }
});

app.listen(3000, () => {
    console.log("DirectorService running on http://localhost:3000");
});
