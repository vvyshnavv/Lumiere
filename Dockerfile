FROM node:20-bookworm-slim AS frontend-builder

WORKDIR /app/frontend
COPY artifacts/movie-recommender/package*.json ./
RUN npm ci
COPY artifacts/movie-recommender/ ./
RUN npm run build

FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=10000

WORKDIR /app/api-server
COPY artifacts/api-server/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY artifacts/api-server/ ./
COPY --from=frontend-builder /app/frontend/dist /app/movie-recommender/dist

EXPOSE 10000

CMD ["sh", "-c", "gunicorn --bind 0.0.0.0:${PORT:-10000} app:app"]
