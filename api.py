from fastapi import FastAPI
from search import search, recommend, discover, load_ratings, save_ratings, load_favorites, save_favorites, get_movie_details
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class Rating(BaseModel):
    id: int
    title: str
    genre_ids: list[int]
    rating: int
    poster: str | None = None

class Favorite(BaseModel):
    id: int
    title: str
    poster: str | None=None


@app.get("/search")
def search_endpoint(q: str):
    results = search(q)[:10]
    return [
        {
            "id": m["id"],
            "title": m["title"],
            "year": m.get("release_date", "")[:4],
            "genre_ids": m["genre_ids"],
            "poster": m.get("poster_path")
        }
        for m in results
    ]

@app.get("/movie/{movie_id}")
def movie_endpoint(movie_id: int):
    m = get_movie_details(movie_id)
    return {
        "id": m["id"],
        "title": m["title"],
        "year": m.get("release_date", "")[:4],
        "overview": m.get("overview"),
        "poster": m.get("poster_path"),
        "genres": [g["name"] for g in m.get("genres", [])],
        "genre_ids": [g["id"] for g in m.get("genres", [])],
        "cast": [c["name"] for c in m.get("credits", {}).get("cast", [])[:5]],
    }

@app.get("/recommend")
def recommend_endpoint():
    return recommend()

@app.post("/rate")
def rate_endpoint(item: Rating):
    ratings = load_ratings()
    ratings = [r for r in ratings if r["id"] != item.id]
    ratings.append({
        "id": item.id,
        "title": item.title,
        "genre_ids": item.genre_ids,
        "rating": item.rating,
        "poster": item.poster
    })
    save_ratings(ratings)
    return {"status": "ok"}

@app.get("/trending")
def trending_endpoint():
    movies = discover()[:20]
    return [
        {
            "id": m["id"],
            "title": m["title"],
            "poster": m.get("poster_path"),
            "genre_ids": m.get("genre_ids", [])
        }
        for m in movies
    ]

@app.post("/favorite")
def favorite_endpoint(f: Favorite):
    favorites = load_favorites()
    for movie in favorites:
        if movie["id"] == f.id:
            favorites.remove(movie)
            save_favorites(favorites)
            return {"ok": True, "favorite": False}
    favorites.append(f.model_dump())
    save_favorites(favorites)
    return {"ok": True, "favorite": True}

@app.get("/favorites")
def favorites_endpoint():
    return load_favorites()

@app.get("/ratings")
def ratings_endpoint():
    return load_ratings()