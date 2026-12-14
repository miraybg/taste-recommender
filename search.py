import os
import requests
import json

TOKEN = os.environ["TMDB_TOKEN"]



def search(title): 
    r = requests.get(
        "https://api.themoviedb.org/3/search/movie",
        headers={"Authorization": f"Bearer {TOKEN}"},
        params={"query": title},
    )
    return r.json()["results"]

def get_genres():
    r = requests.get(
        "https://api.themoviedb.org/3/genre/movie/list?language=en", 
        headers={"Authorization": f"Bearer {TOKEN}"},
    )
    data = r.json()
    genre_list = data['genres']

    result = {}
    for g in genre_list:
        result[g["id"]] = g["name"]
    return result

def get_movie_details(movie_id):
    r = requests.get(
        f"https://api.themoviedb.org/3/movie/{movie_id}",
        headers={"Authorization": f"Bearer {TOKEN}"},
        params={"append_to_response": "credits"},
    )
    return r.json()

def load_ratings():
    try:
        with open("ratings.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def save_ratings(ratings):
    with open("ratings.json", "w") as f:
        json.dump(ratings, f)

def calculate_test():
    ratings = load_ratings()

    total_ratings = {}
    number_of_ratings = {}

    for i in ratings:
        for gid in i["genre_ids"]:
            total_ratings[gid] = total_ratings.get(gid, 0) + i["rating"]
            number_of_ratings[gid] = number_of_ratings.get(gid, 0) + 1

    taste = {}

    for gid in total_ratings:
        taste[gid] = total_ratings[gid] / number_of_ratings[gid]
    return taste

def discover(genre_ids=None, exclude_ids=None, pages=1):
    all_results = []
    for page in range(1, pages + 1):
        params = {
            "include_adult": "false",
            "include_video": "false",
            "language": "en-US",
            "page": 1,
            "sort_by": "popularity.desc",
        }
        if genre_ids:
            params["with_genres"] = "|".join(str(g) for g in genre_ids)
        if exclude_ids:
            params["without_genres"] = "'".join(str(g) for g in exclude_ids)
        r = requests.get(
            "https://api.themoviedb.org/3/discover/movie", 
            headers={"Authorization": f"Bearer {TOKEN}"},
            params = params
        )
        all_results.extend(r.json().get("results", []))
    return all_results

def recommend():
    taste = calculate_test()
    ratings = load_ratings()
    rated_ids = {r["id"] for r in ratings}

    liked = [g for g in taste if taste[g] > 3.0]
    top = sorted(liked, key=lambda g: taste[g], reverse=True)[:3]
    disliked = [g for g in taste if taste[g] <= 2.0]

    movies = []
    if top:
        for gid in top:
            movies.extend(discover([gid], disliked, pages=2))
    else:
        movies = discover(None, disliked, pages=2)

    score = []
    seen_ids = set()

    for movie in movies:
        if movie["id"] in rated_ids or movie["id"] in seen_ids:
            continue
        seen_ids.add(movie["id"])

        result = 0
        for gid in movie["genre_ids"]:
            if gid in taste:
                result += (taste[gid] - 3.0)

        if result > 0:
            match_score = round(min(5.0, 3.0 + (result / max(1, len(movie["genre_ids"])))), 2)
            score.append({
                "id": movie["id"],
                "title": movie["title"],
                "poster": movie.get("poster_path"),
                "genre_ids": movie.get("genre_ids", []),
                "score": match_score
            })

    return sorted(score, key=lambda m: m["score"], reverse=True)[:15]
def load_favorites():
    try:
        with open("favorites.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def save_favorites(favorites):
    with open("favorites.json", "w") as f:
        json.dump(favorites, f)





# genres = get_genres()


# while True:
#     print("1 - Search and rate a movie")
#     print("2 - Get recommendations")
#     print("3 - Quit")
#     choice = input("Choose: ")

#     if choice == "1":
#         user_search = input("Search: ")
#         results = search(user_search)[:5]
#         for i, movie in enumerate(results, start=1):
#             names = [genres.get(gid, "Unknown") for gid in movie["genre_ids"]]
#             print(i, movie["title"], movie.get("release_date", "")[:4], ", ".join(names), movie["vote_average"])

#         user_pick = int(input("Pick the movie: "))
#         chosen = results[user_pick - 1]

#         user_rating = int(input("Rate the movie: "))
#         print(chosen["title"], user_rating)

#         rating_entry = {
#             "id": chosen["id"],
#             "title": chosen["title"],
#             "genre_ids": chosen["genre_ids"],
#             "rating": user_rating
#         }
#         ratings = load_ratings()
#         ratings.append(rating_entry)
#         save_ratings(ratings)

#     elif choice == "2":
#         for m in recommend():
#             print(m["title"], f"{m['score']:.2f}")
#     elif choice == "3":
#         break