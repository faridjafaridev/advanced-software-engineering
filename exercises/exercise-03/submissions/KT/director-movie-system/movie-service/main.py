
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import urllib.request
import urllib.parse
import urllib.error
import json

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

movies = [
    {"id": 1, "title": "Interstellar", "director": "Christopher Nolan"},
    {"id": 2, "title": "Inception", "director": "Christopher Nolan"},
    {"id": 3, "title": "Good Will Hunting", "director": "Gus Van Sant"}
]

@app.get("/movies")
def get_all_movies():
    return movies

@app.get("/movies/search/{title}")
def search_movie(title: str):
    for movie in movies:
        if movie["title"].lower() == title.lower():
            return movie

    return {"message": "Movie not found"}

@app.get("/movies/by-director/{name}")
def get_movies_by_director(name: str):
    encoded_name = urllib.parse.quote(name, safe="")
    url = f"http://127.0.0.1:3000/directors/search/{encoded_name}"

    try:
        with urllib.request.urlopen(url) as response:
            director = json.loads(response.read().decode())

    except urllib.error.HTTPError as error:
        if error.code == 404:
            raise HTTPException(
                status_code=404,
                detail="Director not found"
            )
        raise HTTPException(status_code=502, detail="DirectorService error")

    except urllib.error.URLError:
        raise HTTPException(
            status_code=503,
            detail="DirectorService is unavailable"
        )

    director_movies = [
        movie for movie in movies
        if movie["director"].lower() == director["name"].lower()
    ]

    return {
        "director": director,
        "movies": director_movies
    }
