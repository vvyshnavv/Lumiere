# Luimere

Luimere is a movie recommendation app built with React, Flask, and a K-Means
plus cosine-similarity recommendation model. The React interface and API are
served as one application in production.

## Local Development

Start the API:

```powershell
cd artifacts/api-server
py -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python app.py
```

In a second terminal, start the UI:

```powershell
cd artifacts/movie-recommender
npm install
npm run dev
```

Open `http://localhost:5173/`.

## Render Deployment

This repository includes a `render.yaml` Blueprint and a multi-stage
`Dockerfile`. The Docker build compiles the frontend, copies it into the
Flask service, and runs the combined app using Gunicorn.

1. In Render, select **New > Blueprint**.
2. Connect this GitHub repository.
3. Apply the detected `render.yaml` configuration.

Render will build one web service, health-check it at `/api/healthz`, and
deploy new commits from the linked branch automatically.

## Project Layout

- `artifacts/movie-recommender`: React/Vite frontend
- `artifacts/api-server`: Flask API and ML recommendation pipeline
- `render.yaml`: Render service definition
- `Dockerfile`: production container build
