# 🎬 TASTE — Personalized Movie Recommender

A Netflix-inspired movie discovery and recommendation platform powered by **FastAPI** and the **TMDB API**.

## ✨ Features
- **Mean-Centered Taste Algorithm:** Learns user genre preferences from 1–5 star ratings, rewarding liked genres (`> 3.0`) and penalizing/filtering disliked genres (`<= 2.0`).
- **Dynamic Carousels & Full-Screen Grid Views:** Browse *Trending*, *Recommended For You (% Match)*, *My Favorites*, and *My Ratings*.
- **Interactive Movie Details Modal:** Inspect cast, genres, overview, and update ratings or favorites in real time.

## 🚀 Run Locally
1. Install dependencies: `pip install -r requirements.txt`
2. Add your TMDB Bearer token to `.env` as `TMDB_TOKEN=your_token_here`
3. Start the server: `uvicorn api:app --reload`