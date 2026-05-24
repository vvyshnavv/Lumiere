# Movie Recommendation System — Python/Flask ML Backend

## Overview

An AI-powered movie recommendation engine using **K-Means Clustering** and **Cosine Similarity** to group similar movies and surface the most relevant recommendations for any given film.

## Tech Stack

| Layer       | Technology |
|-------------|-----------|
| Web framework | Flask 3.x |
| ML library  | scikit-learn (KMeans, PCA, cosine_similarity) |
| Data        | Pandas, NumPy |
| Visualisation | Matplotlib |
| Dataset     | Synthetic MovieLens-style (129 movies, ~11k ratings) |

## Project Structure

```
artifacts/api-server/
├── app.py              # Flask application & routes
├── requirements.txt    # Python dependencies
├── README.md           # This file
├── model/
│   └── recommender.py  # ML pipeline (features → K-Means → cosine sim)
└── dataset/
    ├── generate_dataset.py   # Synthetic dataset generator
    ├── movies.csv            # 129 movies with genres
    └── ratings.csv           # ~11,258 user ratings
```

## AI / ML Concepts

### K-Means Clustering
K-Means partitions movies into **k** groups (clusters) by minimising within-cluster variance. Each cluster captures a natural neighbourhood of movies with similar genre profiles and rating patterns. We chose **k=8** via the Elbow Method.

### Feature Engineering
Each movie is represented as a numeric vector:
- `avgRating`  — mean user rating (quality signal)
- `logRatings` — log-transformed rating count (popularity signal)
- `genre_*`    — one-hot columns for each of 19 genres (content signal)

All features are standardised with `StandardScaler` before clustering.

### Cosine Similarity
Within a cluster, movies are ranked by the cosine of the angle between their feature vectors. This is scale-invariant — a niche film with a matching genre fingerprint scores as well as a blockbuster.

### Elbow Method
We train K-Means for k=2..12 and plot inertia (WCSS). The curve's "elbow" — where gains diminish — sits at k=8.

## API Routes

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/healthz` | Health check |
| GET | `/api/movies` | All movies with cluster info |
| GET | `/api/movies/search?q=<title>` | Fuzzy search by title |
| GET | `/api/movies/<id>` | Single movie by ID |
| POST | `/api/recommendations` | Get recommendations `{ "movieTitle": "Toy Story" }` |
| GET | `/api/visualization/cluster-plot` | K-Means scatter plot (base64 PNG) |
| GET | `/api/visualization/elbow-plot` | Elbow method graph (base64 PNG) |
| GET | `/api/stats` | Dataset statistics |

## Setup & Execution (local)

```bash
pip install -r requirements.txt
python dataset/generate_dataset.py   # only needed once
python app.py
```

Server starts on port 8080 by default (or `PORT` env var).

## System Workflow

```
movies.csv + ratings.csv
        │
        ▼
  Feature Engineering
  (avgRating, logRatings, genre one-hot)
        │
        ▼
  StandardScaler normalisation
        │
        ▼
  K-Means (k=8, k-means++ init)
        │
        ├──▶  Cluster labels stored per movie
        │
  Query: "Toy Story"
        │
        ├──▶  Find cluster (Cluster 1: Animation/Adventure)
        │
        ├──▶  Cosine similarity against cluster peers
        │
        └──▶  Top-5 recommendations + similarity scores
```

## Future Scope

- **Collaborative filtering** on the full user×movie rating matrix (SVD / ALS)
- **NLP embeddings** of plot synopses for richer content matching
- **User personalisation** — per-user cluster affinity scores
- **Online learning** — re-fit incrementally as new ratings arrive
- **Redis caching** for visualisation routes (immutable after model fit)
- **Larger dataset** — full MovieLens 25M for production-grade recommendations
