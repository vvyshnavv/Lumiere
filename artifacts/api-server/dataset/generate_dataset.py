"""
Dataset Generator for Movie Recommendation System
Generates a MovieLens-style dataset with movies and ratings.
This script creates synthetic but realistic data for demonstration purposes.
"""

import pandas as pd
import numpy as np
import os

np.random.seed(42)

# ── Movie data (MovieLens-style) ─────────────────────────────────────────────
movies_data = [
    (1,  "Toy Story (1995)",                    "Adventure|Animation|Children|Comedy|Fantasy"),
    (2,  "Jumanji (1995)",                       "Adventure|Children|Fantasy"),
    (3,  "Grumpier Old Men (1995)",              "Comedy|Romance"),
    (4,  "Waiting to Exhale (1995)",             "Comedy|Drama|Romance"),
    (5,  "Father of the Bride Part II (1995)",   "Comedy"),
    (6,  "Heat (1995)",                          "Action|Crime|Thriller"),
    (7,  "Sabrina (1995)",                       "Comedy|Romance"),
    (8,  "Tom and Huck (1995)",                  "Adventure|Children"),
    (9,  "Sudden Death (1995)",                  "Action"),
    (10, "GoldenEye (1995)",                     "Action|Adventure|Thriller"),
    (11, "American President, The (1995)",       "Comedy|Drama|Romance"),
    (12, "Dracula: Dead and Loving It (1995)",   "Comedy|Horror"),
    (13, "Balto (1995)",                         "Adventure|Animation|Children"),
    (14, "Nixon (1995)",                         "Drama"),
    (15, "Cutthroat Island (1995)",              "Action|Adventure|Romance"),
    (16, "Casino (1995)",                        "Crime|Drama"),
    (17, "Sense and Sensibility (1995)",         "Drama|Romance"),
    (18, "Four Rooms (1995)",                    "Comedy|Thriller"),
    (19, "Ace Ventura: When Nature Calls (1995)","Comedy"),
    (20, "Money Train (1995)",                   "Action|Comedy|Crime|Drama|Thriller"),
    (21, "Get Shorty (1995)",                    "Comedy|Crime|Thriller"),
    (22, "Copycat (1995)",                       "Crime|Drama|Horror|Mystery|Thriller"),
    (23, "Assassins (1995)",                     "Action|Crime|Thriller"),
    (24, "Powder (1995)",                        "Drama|Sci-Fi"),
    (25, "Leaving Las Vegas (1995)",             "Drama|Romance"),
    (26, "Othello (1995)",                       "Drama"),
    (27, "Now and Then (1995)",                  "Children|Drama"),
    (28, "Persuasion (1995)",                    "Drama|Romance"),
    (29, "City of Lost Children, The (1995)",    "Adventure|Drama|Fantasy|Mystery|Sci-Fi"),
    (30, "Shanghai Triad (1995)",                "Crime|Drama"),
    (31, "Dangerous Minds (1995)",               "Drama"),
    (32, "Twelve Monkeys (1995)",                "Mystery|Sci-Fi|Thriller"),
    (34, "Babe (1995)",                          "Children|Drama"),
    (36, "Dead Man (1995)",                      "Adventure|Drama|Western"),
    (47, "Seven (Se7en) (1995)",                 "Mystery|Thriller"),
    (50, "Usual Suspects, The (1995)",           "Crime|Mystery|Thriller"),
    (52, "Mighty Aphrodite (1995)",              "Comedy|Drama|Romance"),
    (62, "Mr. Holland's Opus (1995)",            "Drama|Romance"),
    (70, "From Dusk Till Dawn (1996)",           "Action|Comedy|Horror|Thriller"),
    (110,"Braveheart (1995)",                    "Action|Drama|War"),
    (150,"Apollo 13 (1995)",                     "Adventure|Drama|IMAX"),
    (153,"Batman Forever (1995)",                "Action|Adventure|Comedy"),
    (160,"Desperado (1995)",                     "Action|Romance|Thriller"),
    (165,"Die Hard: With a Vengeance (1995)",    "Action|Crime|Thriller"),
    (168,"Waterworld (1995)",                    "Action|Adventure|Sci-Fi"),
    (173,"Judge Dredd (1995)",                   "Action|Crime|Sci-Fi"),
    (176,"Kids (1995)",                          "Drama"),
    (181,"Return of the Pink Panther, The (1975)","Comedy|Mystery"),
    (185,"Net, The (1995)",                      "Action|Crime|Thriller"),
    (186,"Nine Months (1995)",                   "Comedy|Drama|Romance"),
    (187,"Murder in the First (1995)",           "Crime|Drama|Thriller"),
    (188,"Postino, Il (The Postman) (1994)",     "Drama|Romance"),
    (193,"Showgirls (1995)",                     "Drama"),
    (196,"Species (1995)",                       "Horror|Sci-Fi"),
    (197,"Stars Fell on Henrietta, The (1995)", "Drama|Western"),
    (198,"Strange Days (1995)",                  "Action|Crime|Drama|Mystery|Sci-Fi|Thriller"),
    (200,"Shawshank Redemption, The (1994)",     "Crime|Drama"),
    (222,"Pulp Fiction (1994)",                  "Comedy|Crime|Drama|Thriller"),
    (260,"Star Wars: Episode IV - A New Hope (1977)", "Action|Adventure|Sci-Fi"),
    (296,"Pulp Fiction (1994)",                  "Comedy|Crime|Drama|Thriller"),
    (318,"Shawshank Redemption, The (1994)",     "Crime|Drama"),
    (356,"Forrest Gump (1994)",                  "Comedy|Drama|Romance|War"),
    (480,"Jurassic Park (1993)",                 "Action|Adventure|Sci-Fi|Thriller"),
    (527,"Schindler's List (1993)",              "Drama|War"),
    (541,"Blade Runner (1982)",                  "Action|Sci-Fi|Thriller"),
    (589,"Terminator 2: Judgment Day (1991)",    "Action|Sci-Fi"),
    (593,"Silence of the Lambs, The (1991)",     "Crime|Horror|Thriller"),
    (608,"Fargo (1996)",                         "Comedy|Crime|Drama|Thriller"),
    (648,"Mission: Impossible (1996)",           "Action|Adventure|Mystery|Thriller"),
    (736,"Twister (1996)",                       "Action|Adventure|Romance|Thriller"),
    (858,"Godfather, The (1972)",                "Crime|Drama"),
    (1196,"Star Wars: Episode V - The Empire Strikes Back (1980)", "Action|Adventure|Sci-Fi"),
    (1210,"Star Wars: Episode VI - Return of the Jedi (1983)", "Action|Adventure|Sci-Fi"),
    (1270,"Back to the Future (1985)",           "Adventure|Comedy|Sci-Fi"),
    (1580,"Men in Black (1997)",                 "Action|Comedy|Sci-Fi"),
    (1617,"L.A. Confidential (1997)",            "Crime|Film-Noir|Mystery|Thriller"),
    (1721,"Titanic (1997)",                      "Drama|Romance"),
    (2028,"Saving Private Ryan (1998)",          "Action|Drama|War"),
    (2571,"Matrix, The (1999)",                  "Action|Sci-Fi|Thriller"),
    (2858,"American Beauty (1999)",              "Comedy|Drama|Romance"),
    (3578,"Gladiator (2000)",                    "Action|Adventure|Drama"),
    (4226,"Memento (2000)",                      "Mystery|Thriller"),
    (4306,"Shrek (2001)",                        "Adventure|Animation|Children|Comedy|Fantasy|Romance"),
    (4993,"Lord of the Rings: The Fellowship of the Ring, The (2001)", "Adventure|Fantasy"),
    (5952,"Lord of the Rings: The Two Towers, The (2002)", "Adventure|Fantasy"),
    (7153,"Lord of the Rings: The Return of the King, The (2003)", "Action|Adventure|Drama|Fantasy"),
    (8961,"Incredibles, The (2004)",             "Action|Adventure|Animation|Children|Comedy"),
    (33794,"Batman Begins (2005)",               "Action|Crime|IMAX"),
    (54001,"300 (2007)",                         "Action|Drama|War"),
    (58559,"Dark Knight, The (2008)",            "Action|Crime|Drama|IMAX|Thriller"),
    (68954,"Up (2009)",                          "Adventure|Animation|Children|Drama"),
    (72998,"Avatar (2009)",                      "Action|Adventure|Sci-Fi|IMAX"),
    (79132,"Inception (2010)",                   "Action|Crime|Drama|Mystery|Sci-Fi|Thriller|IMAX"),
    (91529,"Dark Knight Rises, The (2012)",      "Action|Adventure|Crime|IMAX"),
    (96079,"Silver Linings Playbook (2012)",     "Comedy|Drama|Romance"),
    (106782,"Wolf of Wall Street, The (2013)",   "Comedy|Crime|Drama"),
    (109374,"Gravity (2013)",                    "Action|Drama|Sci-Fi|IMAX"),
    (112552,"Whiplash (2014)",                   "Drama"),
    (115149,"Guardians of the Galaxy (2014)",    "Action|Adventure|Comedy|Sci-Fi"),
    (122882,"Mad Max: Fury Road (2015)",         "Action|Adventure|Sci-Fi|Thriller"),
    (122904,"Hateful Eight, The (2015)",         "Crime|Drama|Mystery|Thriller|Western"),
    (131724,"Revenant, The (2015)",              "Action|Adventure|Drama|Western"),
    (134853,"Inside Out (2015)",                 "Adventure|Animation|Children|Comedy|Drama|Fantasy"),
    (152081,"Deadpool (2016)",                   "Action|Adventure|Comedy|Sci-Fi"),
    (164179,"La La Land (2016)",                 "Comedy|Drama|Musical|Romance"),
    (166534,"Hidden Figures (2016)",             "Drama"),
    (168252,"Get Out (2017)",                    "Horror|Mystery|Thriller"),
    (174055,"Coco (2017)",                       "Adventure|Animation|Children|Comedy|Fantasy|Musical"),
    (176101,"Three Billboards Outside Ebbing, Missouri (2017)", "Crime|Drama"),
    (177765,"Black Panther (2018)",              "Action|Adventure|Fantasy|Sci-Fi"),
    (180095,"Avengers: Infinity War (2018)",     "Action|Adventure|Sci-Fi"),
    (193581,"Bohemian Rhapsody (2018)",          "Drama|Musical"),
    (193609,"Avengers: Endgame (2019)",          "Action|Adventure|Drama|Sci-Fi"),
    (197306,"1917 (2019)",                       "Drama|War"),
    (200673,"Parasite (Gisaengchung) (2019)",    "Comedy|Drama|Thriller"),
    (203086,"Joker (2019)",                      "Crime|Drama|Thriller"),
    (209103,"Ford v Ferrari (2019)",             "Action|Drama"),
    (213780,"Tenet (2020)",                      "Action|Sci-Fi|Thriller"),
    (215746,"Soul (2020)",                       "Adventure|Animation|Comedy|Drama|Fantasy|Musical"),
    (219029,"Nomadland (2020)",                  "Drama|Western"),
    (225008,"Dune (2021)",                       "Action|Adventure|Drama|Sci-Fi"),
    (230291,"Spider-Man: No Way Home (2021)",    "Action|Adventure|Sci-Fi"),
    (231522,"No Time to Die (2021)",             "Action|Adventure|Thriller"),
    (234773,"Top Gun: Maverick (2022)",          "Action|Drama"),
    (240397,"Everything Everywhere All at Once (2022)", "Action|Comedy|Drama|Fantasy|Sci-Fi"),
    (240415,"The Batman (2022)",                 "Action|Crime|Drama|Mystery|Thriller"),
    (249270,"Oppenheimer (2023)",                "Drama|History|Thriller"),
    (249274,"Barbie (2023)",                     "Adventure|Comedy|Fantasy"),
    (250322,"Killers of the Flower Moon (2023)", "Crime|Drama|History|Western"),
]

# ── Build movies DataFrame ────────────────────────────────────────────────────
movies_df = pd.DataFrame(movies_data, columns=["movieId", "title", "genres"])

# ── Generate realistic ratings ───────────────────────────────────────────────
genre_bias = {
    "Drama":     0.2,  "Action":    0.1,  "Comedy":    0.0,
    "Thriller":  0.1,  "Romance":   0.0,  "Sci-Fi":    0.2,
    "Adventure": 0.1,  "Animation": 0.3,  "Crime":     0.2,
    "Horror":   -0.1,  "Fantasy":   0.1,  "Mystery":   0.2,
    "War":       0.2,  "Musical":   0.1,  "Western":   0.0,
    "Children":  0.1,  "History":   0.1,  "Film-Noir": 0.2,
}

ratings_list = []
user_ids = np.arange(1, 201)

for _, movie in movies_df.iterrows():
    mid  = movie["movieId"]
    gens = movie["genres"].split("|")

    base_rating = 3.2
    for g in gens:
        base_rating += genre_bias.get(g, 0)
    base_rating = min(max(base_rating, 2.5), 4.8)

    n_ratings = np.random.randint(20, 150)
    sampled_users = np.random.choice(user_ids, size=n_ratings, replace=False)

    for uid in sampled_users:
        r = np.clip(np.random.normal(base_rating, 0.8), 0.5, 5.0)
        r = round(r * 2) / 2          # half-star steps
        ts = np.random.randint(820454400, 1700000000)
        ratings_list.append((uid, mid, r, ts))

ratings_df = pd.DataFrame(ratings_list, columns=["userId", "movieId", "rating", "timestamp"])

# ── Save ──────────────────────────────────────────────────────────────────────
out_dir = os.path.dirname(__file__)
movies_df.to_csv(os.path.join(out_dir, "movies.csv"), index=False)
ratings_df.to_csv(os.path.join(out_dir, "ratings.csv"), index=False)

print(f"Saved {len(movies_df)} movies and {len(ratings_df)} ratings.")
