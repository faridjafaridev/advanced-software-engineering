
const MovieComponent = require("./MovieComponent");

const myMovies = new MovieComponent();

myMovies.addMovie("Interstellar", "Christopher Nolan");
myMovies.addMovie("Inception", "Christopher Nolan");
myMovies.addMovie("Good Will Hunting", "Gus Van Sant");

console.log("All Movies:");
console.log(myMovies.getAllMovies());

console.log("Search Result:");
console.log(myMovies.findMovie("Interstellar"));