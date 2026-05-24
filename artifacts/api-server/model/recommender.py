"""
Movie Recommendation Model using K-Means Clustering + Cosine Similarity
========================================================================
Workflow
--------
1. Load movies.csv and ratings.csv from the dataset folder.
2. Build a movie–feature matrix (avg rating, genre one-hot, rating count).
3. Apply StandardScaler for normalisation.
4. Fit K-Means to cluster movies into groups of similar films.
5. For a query movie, retrieve its cluster peers and rank them by cosine
   similarity to the query vector — returning the top-N closest matches.
6. Generate two Matplotlib graphs:
   - Cluster scatter plot  (PCA to 2-D for visualisation)
   - Elbow method graph    (inertia vs. k)

Future scope
------------
- Add collaborative filtering on the user–movie rating matrix.
- Incorporate NLP embeddings of plot synopses for richer features.
- Support user-level personalisation (per-user cluster membership).
- Deploy behind a caching layer (Redis) for sub-millisecond repeat queries.
"""

import os
import io
import base64
import logging
from collections import Counter

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")           # non-interactive backend — safe inside Flask
import matplotlib.pyplot as plt

from sklearn.preprocessing import StandardScaler, MultiLabelBinarizer
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics.pairwise import cosine_similarity

logger = logging.getLogger(__name__)

# ── Constants ────────────────────────────────────────────────────────────────
DATASET_DIR  = os.path.join(os.path.dirname(__file__), "..", "dataset")
N_CLUSTERS   = 8       # chosen via elbow method (see get_elbow_plot)
RANDOM_STATE = 42

# ── Helpers ──────────────────────────────────────────────────────────────────

def _fig_to_b64(fig: plt.Figure) -> str:
    """Render a Matplotlib figure to a base-64 PNG string."""
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", dpi=130,
                facecolor=fig.get_facecolor())
    buf.seek(0)
    data = base64.b64encode(buf.read()).decode("utf-8")
    plt.close(fig)
    return data


# ── Main model class ─────────────────────────────────────────────────────────

class MovieRecommender:
    """
    Encapsulates the K-Means clustering pipeline and recommendation logic.

    Attributes
    ----------
    movies_df   : raw movies table (movieId, title, genres)
    ratings_df  : raw ratings table (userId, movieId, rating, timestamp)
    feature_df  : engineered feature matrix aligned with movies_df
    scaled      : standardised feature matrix fed into K-Means
    kmeans      : fitted KMeans model
    clusters    : array of cluster labels for every movie
    movie_stats : DataFrame with avgRating, numRatings, clusterId per movie
    """

    def __init__(self) -> None:
        self.movies_df   = None
        self.ratings_df  = None
        self.feature_df  = None
        self.scaled      = None
        self.kmeans      = None
        self.clusters    = None
        self.movie_stats = None
        self._scaler     = StandardScaler()
        self._mlb        = MultiLabelBinarizer()
        self._pca2       = None        # PCA(n_components=2) for visualisation
        self._coords2    = None        # 2-D projection of every movie

    # ── Data loading ─────────────────────────────────────────────────────────

    def load_data(self) -> None:
        """Load movies.csv and ratings.csv from the dataset directory."""
        movies_path  = os.path.join(DATASET_DIR, "movies.csv")
        ratings_path = os.path.join(DATASET_DIR, "ratings.csv")

        if not os.path.exists(movies_path) or not os.path.exists(ratings_path):
            logger.info("Dataset not found — generating synthetic data …")
            _generate_dataset()

        self.movies_df  = pd.read_csv(movies_path)
        self.ratings_df = pd.read_csv(ratings_path)

        # de-duplicate movies by movieId (keep first occurrence)
        self.movies_df = (self.movies_df
                          .drop_duplicates(subset="movieId")
                          .reset_index(drop=True))

        logger.info(
            "Loaded %d movies and %d ratings",
            len(self.movies_df), len(self.ratings_df),
        )

    # ── Feature engineering ───────────────────────────────────────────────────

    def build_features(self) -> None:
        """
        Construct a numeric feature vector for every movie:
        - avgRating    : mean of all user ratings (captures quality signal)
        - numRatings   : log-transformed count    (popularity signal)
        - genre_*      : one-hot columns for each genre (content signal)

        These three signal types give K-Means enough diversity to form
        meaningful clusters rather than just grouping by genre alone.
        """
        # -- rating statistics per movie -------------------------------------
        stats = (self.ratings_df
                 .groupby("movieId")["rating"]
                 .agg(avgRating="mean", numRatings="count")
                 .reset_index())

        merged = self.movies_df.merge(stats, on="movieId", how="left")
        merged["avgRating"]  = merged["avgRating"].fillna(merged["avgRating"].median())
        merged["numRatings"] = merged["numRatings"].fillna(0).astype(int)

        # log-transform rating count to reduce skew from blockbusters
        merged["logRatings"] = np.log1p(merged["numRatings"])

        # -- genre one-hot encoding ------------------------------------------
        genre_lists = merged["genres"].str.split("|").tolist()
        genre_matrix = self._mlb.fit_transform(genre_lists)
        genre_df     = pd.DataFrame(
            genre_matrix,
            columns=[f"genre_{g}" for g in self._mlb.classes_],
        )

        # -- assemble feature matrix -----------------------------------------
        self.feature_df = pd.concat(
            [merged[["movieId", "title", "genres", "avgRating",
                      "numRatings", "logRatings"]].reset_index(drop=True),
             genre_df],
            axis=1,
        )

        numeric_cols = ["avgRating", "logRatings"] + list(genre_df.columns)
        self.scaled  = self._scaler.fit_transform(self.feature_df[numeric_cols])

        logger.info("Features built: %d movies × %d features",
                    *self.scaled.shape)

    # ── K-Means clustering ────────────────────────────────────────────────────

    def fit_kmeans(self) -> None:
        """
        Fit K-Means with N_CLUSTERS clusters.

        K-Means groups movies by minimising intra-cluster variance across the
        standardised feature space.  The optimal k was selected using the
        elbow method (see get_elbow_plot) where inertia stops decreasing
        sharply — balancing cluster cohesion with interpretability.
        """
        self.kmeans   = KMeans(
            n_clusters=N_CLUSTERS,
            init="k-means++",      # smarter initialisation → fewer iterations
            n_init=10,
            random_state=RANDOM_STATE,
        )
        self.clusters = self.kmeans.fit_predict(self.scaled)

        self.feature_df["clusterId"] = self.clusters

        # precompute 2-D PCA projection for the scatter plot
        self._pca2    = PCA(n_components=2, random_state=RANDOM_STATE)
        self._coords2 = self._pca2.fit_transform(self.scaled)

        # build the convenience stats table used by API responses
        self.movie_stats = self.feature_df[[
            "movieId", "title", "genres",
            "avgRating", "numRatings", "clusterId",
        ]].copy()

        logger.info("K-Means fitted.  Cluster distribution: %s",
                    dict(Counter(self.clusters)))

    # ── Recommendation ────────────────────────────────────────────────────────

    def recommend(
        self,
        movie_title: str,
        n: int = 5,
    ) -> dict:
        """
        Return the top-n most similar movies to *movie_title*.

        Algorithm
        ---------
        1. Fuzzy-match the title to handle partial input / case differences.
        2. Find the movie's cluster (K-Means label).
        3. Retrieve all other movies in the same cluster (same "neighbourhood").
        4. Rank cluster peers by cosine similarity of their feature vectors.
        5. Return the top-n peers plus metadata about the cluster.

        Cosine similarity measures the angle between feature vectors,
        making it scale-invariant — a less-rated film with a similar genre
        profile still scores highly against a popular one.
        """
        if self.movie_stats is None:
            raise RuntimeError("Model not initialised — call fit() first.")

        # -- fuzzy title match -----------------------------------------------
        title_lower = movie_title.lower().strip()
        mask = self.movie_stats["title"].str.lower().str.contains(
            title_lower, regex=False, na=False
        )
        candidates = self.movie_stats[mask]

        if candidates.empty:
            return {"error": f"No movie found matching '{movie_title}'"}

        # prefer the closest-length match
        query_row = candidates.iloc[
            (candidates["title"].str.len() - len(movie_title)).abs().argmin()
        ]
        query_id      = query_row["movieId"]
        cluster_id    = int(query_row["clusterId"])
        query_idx     = self.feature_df[
            self.feature_df["movieId"] == query_id
        ].index[0]

        # -- cosine similarity within the cluster ----------------------------
        cluster_mask  = self.feature_df["clusterId"] == cluster_id
        cluster_idxs  = self.feature_df[cluster_mask].index.tolist()

        query_vec     = self.scaled[query_idx].reshape(1, -1)
        cluster_vecs  = self.scaled[cluster_idxs]
        sims          = cosine_similarity(query_vec, cluster_vecs)[0]

        # sort descending, drop the query itself
        order = np.argsort(sims)[::-1]
        recs  = []
        rank  = 1
        for pos in order:
            idx = cluster_idxs[pos]
            row = self.feature_df.iloc[idx]
            if int(row["movieId"]) == int(query_id):
                continue
            recs.append({
                "movieId":         int(row["movieId"]),
                "title":           str(row["title"]),
                "genres":          str(row["genres"]),
                "avgRating":       round(float(row["avgRating"]), 2),
                "numRatings":      int(row["numRatings"]),
                "clusterId":       int(row["clusterId"]),
                "similarityScore": round(float(sims[pos]), 4),
                "rank":            rank,
            })
            rank += 1
            if rank > n:
                break

        # -- cluster statistics ----------------------------------------------
        cluster_movies = self.movie_stats[
            self.movie_stats["clusterId"] == cluster_id
        ]
        all_genres = []
        for g_str in cluster_movies["genres"]:
            all_genres.extend(g_str.split("|"))
        top_genres = [g for g, _ in Counter(all_genres).most_common(5)]

        cluster_info = {
            "clusterId":   cluster_id,
            "clusterSize": int(len(cluster_movies)),
            "topGenres":   top_genres,
            "avgRating":   round(float(cluster_movies["avgRating"].mean()), 2),
        }

        # -- explanation (AI concepts) ----------------------------------------
        explanation = (
            f"This recommendation uses K-Means Clustering (k={N_CLUSTERS}) "
            f"to group movies with similar genre profiles and rating patterns. "
            f"'{query_row['title']}' belongs to Cluster {cluster_id}, "
            f"which contains {len(cluster_movies)} movies whose dominant "
            f"genres are {', '.join(top_genres[:3])}. "
            f"Within this cluster, movies are re-ranked using Cosine Similarity "
            f"on their scaled feature vectors — measuring the angular distance "
            f"between genre and rating fingerprints — to surface the closest matches."
        )

        return {
            "inputMovie":    query_row.to_dict(),
            "recommendations": recs,
            "clusterInfo":   cluster_info,
            "aiExplanation": explanation,
        }

    # ── Visualisations ───────────────────────────────────────────────────────

    def get_cluster_plot(self) -> dict:
        """
        PCA scatter plot of all movies coloured by cluster.

        PCA reduces the high-dimensional feature space to 2 components so we
        can plot each movie as a point.  Proximity in the plot corresponds to
        feature similarity.  Each colour group is one K-Means cluster.
        """
        PALETTE = [
            "#e63946", "#f4a261", "#2a9d8f", "#457b9d",
            "#a8dadc", "#e9c46a", "#264653", "#f77f00",
        ]

        fig, ax = plt.subplots(figsize=(10, 7))
        fig.patch.set_facecolor("#0f172a")
        ax.set_facecolor("#1e293b")

        for cid in range(N_CLUSTERS):
            mask = self.clusters == cid
            ax.scatter(
                self._coords2[mask, 0],
                self._coords2[mask, 1],
                c=PALETTE[cid % len(PALETTE)],
                label=f"Cluster {cid}",
                alpha=0.75,
                s=60,
                edgecolors="none",
            )

        ax.set_title("K-Means Movie Clusters (PCA 2D Projection)",
                     color="white", fontsize=14, pad=14)
        ax.set_xlabel("Principal Component 1", color="#94a3b8", fontsize=11)
        ax.set_ylabel("Principal Component 2", color="#94a3b8", fontsize=11)
        ax.tick_params(colors="#64748b")
        for spine in ax.spines.values():
            spine.set_edgecolor("#334155")

        legend = ax.legend(
            loc="upper right", framealpha=0.3,
            labelcolor="white", facecolor="#1e293b", edgecolor="#334155",
            fontsize=9,
        )

        var_explained = self._pca2.explained_variance_ratio_.sum() * 100
        fig.text(0.5, -0.02,
                 f"PCA explains {var_explained:.1f}% of total variance",
                 ha="center", color="#64748b", fontsize=9)

        return {
            "image":       _fig_to_b64(fig),
            "title":       "K-Means Cluster Scatter Plot",
            "description": (
                "Each dot is a movie projected onto 2 principal components via PCA. "
                "Colors represent K-Means cluster assignments. "
                "Movies close together share similar genre profiles and rating patterns."
            ),
        }

    def get_elbow_plot(self) -> dict:
        """
        Elbow method graph — inertia vs. number of clusters (k=2..12).

        The 'elbow' is the point where adding more clusters yields diminishing
        returns in reducing inertia (within-cluster sum of squares).
        We selected k=8 as the optimal trade-off for this dataset.
        """
        k_range = range(2, 13)
        inertias = []
        for k in k_range:
            km = KMeans(n_clusters=k, init="k-means++",
                        n_init=5, random_state=RANDOM_STATE)
            km.fit(self.scaled)
            inertias.append(km.inertia_)

        fig, ax = plt.subplots(figsize=(10, 6))
        fig.patch.set_facecolor("#0f172a")
        ax.set_facecolor("#1e293b")

        ax.plot(list(k_range), inertias,
                marker="o", color="#f59e0b", linewidth=2.5,
                markersize=8, markerfacecolor="#ef4444")

        # annotate the chosen k
        chosen_idx = N_CLUSTERS - 2
        ax.axvline(x=N_CLUSTERS, color="#22d3ee",
                   linestyle="--", linewidth=1.5, alpha=0.8)
        ax.annotate(
            f"  Optimal k={N_CLUSTERS}",
            xy=(N_CLUSTERS, inertias[chosen_idx]),
            color="#22d3ee", fontsize=10,
        )

        ax.set_title("Elbow Method — Optimal Number of Clusters",
                     color="white", fontsize=14, pad=14)
        ax.set_xlabel("Number of Clusters (k)", color="#94a3b8", fontsize=11)
        ax.set_ylabel("Inertia (WCSS)",         color="#94a3b8", fontsize=11)
        ax.tick_params(colors="#64748b")
        for spine in ax.spines.values():
            spine.set_edgecolor("#334155")

        return {
            "image":       _fig_to_b64(fig),
            "title":       "Elbow Method for Optimal k",
            "description": (
                "The elbow method plots within-cluster sum of squares (inertia) against k. "
                "The curve bends at k=8, indicating that adding more clusters beyond this "
                "point gives diminishing improvements — making k=8 the optimal choice."
            ),
        }

    # ── High-level fit ────────────────────────────────────────────────────────

    def fit(self) -> None:
        """Full pipeline: load → engineer features → cluster."""
        self.load_data()
        self.build_features()
        self.fit_kmeans()
        logger.info("MovieRecommender ready.")

    # ── Stats helper ──────────────────────────────────────────────────────────

    def get_stats(self) -> dict:
        """Return dataset-level statistics for the home page info cards."""
        all_genres = []
        for g in self.movies_df["genres"]:
            all_genres.extend(str(g).split("|"))
        top_genres = [g for g, _ in Counter(all_genres).most_common(5)]

        return {
            "totalMovies":   int(len(self.movie_stats)),
            "totalRatings":  int(len(self.ratings_df)),
            "numClusters":   N_CLUSTERS,
            "avgRating":     round(float(self.movie_stats["avgRating"].mean()), 2),
            "topGenres":     top_genres,
            "modelAccuracy": "K-Means (k=8) + Cosine Similarity",
        }


# ── Dataset generator (called on first run if csvs are missing) ───────────────

def _generate_dataset() -> None:
    """Run the dataset generator script."""
    import subprocess, sys
    gen_script = os.path.join(DATASET_DIR, "generate_dataset.py")
    subprocess.run([sys.executable, gen_script], check=True)
