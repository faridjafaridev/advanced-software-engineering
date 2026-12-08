const express = require("express");
const directorService = require("./director");

const app = express();

app.use(express.json());
app.use(express.static("public"));

// Get all directors
app.get("/directors", (req, res) => {
    res.json(directorService.getAllDirectors());
});

// Search director by name
app.get("/directors/search/:name", (req, res) => {
    const result = directorService.getDirectorByName(req.params.name);

    if (!result) {
        return res.status(404).json({
            message: "Director not found"
        });
    }

    res.json(result);
});

// Add a new director
app.post("/directors", (req, res) => {
    const { id, name, title } = req.body;

    const result = directorService.addDirector(id, name, title);

    res.json({ message: result });
});

const PORT = process.env.PORT || 3000;

app.listen(PORT, () => {
    console.log(`Server is running on port ${PORT}`);
});