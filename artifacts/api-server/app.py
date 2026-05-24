"""
Movie Recommendation System — Flask API Backend
================================================
Routes
------
GET  /api/healthz                  — Health check
GET  /api/movies                   — List all movies with cluster info
GET  /api/movies/search?q=<title>  — Search movies by title
GET  /api/movies/<id>              — Get single movie
POST /api/recommendations          — Get recommendations for a movie title
GET  /api/visualization/cluster-plot — Cluster scatter plot (base64 PNG)
GET  /api/visualization/elbow-plot   — Elbow method graph  (base64 PNG)
GET  /api/stats                    — Dataset statistics

System workflow
---------------
1. On startup the ML model is initialised (load → features → K-Means).
2. Flask routes delegate to the MovieRecommender instance.
3. All responses are JSON; images are embedded as base64 PNG strings.
4. CORS is enabled so the React frontend (served on a separate port) can call
   the API freely in development.

Future scope
------------
- Cache /visualization routes (immutable after model fit).
- Add a /api/cluster/<id> route for cluster-level exploration.
- Stream large datasets incrementally via chunked responses.
- Integrate a user-rating endpoint for online learning.
"""

import os
import logging
import sys

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

# ── Logging setup ─────────────────────────────────────────────────────────────
logging.basicConfig(
    stream=sys.stdout,
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s — %(message)s",
)
logger = logging.getLogger(__name__)

# ── Import the recommender model ──────────────────────────────────────────────
sys.path.insert(0, os.path.dirname(__file__))
from model.recommender import MovieRecommender

# ── Flask app setup ───────────────────────────────────────────────────────────
FRONTEND_DIST = os.path.abspath(
    os.environ.get(
        "FRONTEND_DIST",
        os.path.join(os.path.dirname(__file__), "..", "movie-recommender", "dist"),
    )
)

app = Flask(__name__, static_folder=None)
CORS(app, origins="*")   # allow the React frontend to call the API

# ── Initialise the ML model (runs once on startup) ────────────────────────────
logger.info("Initialising Movie Recommendation model …")
recommender = MovieRecommender()
recommender.fit()
logger.info("Model ready — Flask serving on port %s", os.environ.get("PORT", 8080))


# ── Helper ───────────────────────────────────────────────────────────────────

def _movie_row_to_dict(row) -> dict:
    """Convert a movie_stats DataFrame row to an API-safe dict."""
    return {
        "movieId":    int(row["movieId"]),
        "title":      str(row["title"]),
        "genres":     str(row["genres"]),
        "avgRating":  round(float(row["avgRating"]), 2),
        "numRatings": int(row["numRatings"]),
        "clusterId":  int(row["clusterId"]),
    }


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/api/healthz", methods=["GET"])
def health_check():
    """Health check — confirms the server and model are up."""
    return jsonify({"status": "ok"}), 200


@app.route("/api/movies", methods=["GET"])
def list_movies():
    """Return all movies with their cluster assignments and rating stats."""
    movies = [
        _movie_row_to_dict(row)
        for _, row in recommender.movie_stats.iterrows()
    ]
    return jsonify(movies), 200


@app.route("/api/movies/search", methods=["GET"])
def search_movies():
    """
    Fuzzy-search movies by title substring.
    Query param: q (required)
    """
    q = request.args.get("q", "").strip()
    if not q:
        return jsonify({"error": "Missing query parameter 'q'"}), 400

    mask = recommender.movie_stats["title"].str.lower().str.contains(
        q.lower(), regex=False, na=False
    )
    results = [
        _movie_row_to_dict(row)
        for _, row in recommender.movie_stats[mask].head(20).iterrows()
    ]
    return jsonify(results), 200


@app.route("/api/movies/<int:movie_id>", methods=["GET"])
def get_movie(movie_id: int):
    """Return a single movie by its movieId."""
    row = recommender.movie_stats[
        recommender.movie_stats["movieId"] == movie_id
    ]
    if row.empty:
        return jsonify({"error": f"Movie {movie_id} not found"}), 404
    return jsonify(_movie_row_to_dict(row.iloc[0])), 200


@app.route("/api/recommendations", methods=["POST"])
def get_recommendations():
    """
    Return top-N movie recommendations based on K-Means clustering +
    cosine similarity.

    Request body (JSON):
    {
      "movieTitle": "Toy Story",
      "numRecommendations": 5   // optional, default 5
    }
    """
    body = request.get_json(silent=True) or {}
    movie_title = body.get("movieTitle", "").strip()
    n = int(body.get("numRecommendations", 5))

    if not movie_title:
        return jsonify({"error": "movieTitle is required"}), 400

    result = recommender.recommend(movie_title, n=n)

    if "error" in result:
        return jsonify({"error": result["error"]}), 404

    # convert numpy types in inputMovie
    input_movie = result["inputMovie"]
    input_movie = {
        "movieId":    int(input_movie.get("movieId", 0)),
        "title":      str(input_movie.get("title", "")),
        "genres":     str(input_movie.get("genres", "")),
        "avgRating":  round(float(input_movie.get("avgRating", 0)), 2),
        "numRatings": int(input_movie.get("numRatings", 0)),
        "clusterId":  int(input_movie.get("clusterId", 0)),
    }
    result["inputMovie"] = input_movie

    return jsonify(result), 200


@app.route("/api/visualization/cluster-plot", methods=["GET"])
def get_cluster_plot():
    """Return the K-Means cluster scatter plot as a base64 PNG image."""
    plot = recommender.get_cluster_plot()
    return jsonify(plot), 200


@app.route("/api/visualization/elbow-plot", methods=["GET"])
def get_elbow_plot():
    """Return the elbow method graph as a base64 PNG image."""
    plot = recommender.get_elbow_plot()
    return jsonify(plot), 200


@app.route("/api/stats", methods=["GET"])
def get_stats():
    """Return dataset-level statistics for the home page info cards."""
    stats = recommender.get_stats()
    return jsonify(stats), 200


@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve_frontend(path: str):
    """Serve the compiled React app and support client-side routing."""
    if path.startswith("api/"):
        return jsonify({"error": "API route not found"}), 404

    requested_file = os.path.join(FRONTEND_DIST, path)
    if path and os.path.isfile(requested_file):
        return send_from_directory(FRONTEND_DIST, path)

    index_path = os.path.join(FRONTEND_DIST, "index.html")
    if os.path.isfile(index_path):
        return send_from_directory(FRONTEND_DIST, "index.html")

    return jsonify({"error": "Frontend build not found"}), 503


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    # debug=False in production; host=0.0.0.0 so Docker/Replit can reach it
    app.run(host="0.0.0.0", port=port, debug=False)
