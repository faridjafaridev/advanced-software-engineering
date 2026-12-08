class DirectorService {

    constructor() {
        this.directors = [
            { id: 1, name: "Christopher Nolan", title: "Interstellar" },
            { id: 2, name: "Gus Van Sant", title: "Good Will Hunting" },
            { id: 3, name: "Christopher Nolan", title: "Inception" }
        ];
    }

    getAllDirectors() {
        return this.directors;
    }

    getDirectorByName(name) {
        return this.directors.find(
            director => director.name === name
        );
    }

    addDirector(id, name, title) {
        const director = {
            id: id,
            name: name,
            title: title
        };

        this.directors.push(director);
        return "Director added successfully!";
    }
}

const directorService = new DirectorService();

module.exports = directorService;