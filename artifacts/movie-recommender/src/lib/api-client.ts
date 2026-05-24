import { useMutation, useQuery, type QueryKey, type UseQueryOptions } from "@tanstack/react-query";

export interface ApiError {
  error: string;
}

export interface Movie {
  movieId: number;
  title: string;
  genres: string;
  avgRating: number;
  numRatings: number;
  clusterId: number;
}

export interface DatasetStats {
  totalMovies: number;
  totalRatings: number;
  numClusters: number;
  avgRating: number;
  topGenres: string[];
  modelAccuracy: string;
}

export interface VisualizationImage {
  image: string;
  title: string;
  description: string;
}

interface RecommendationInput {
  movieTitle: string;
  numRecommendations?: number;
}

interface RecommendedMovie extends Movie {
  similarityScore: number;
  rank: number;
}

interface RecommendationResult {
  inputMovie: Movie;
  recommendations: RecommendedMovie[];
  clusterInfo: {
    clusterId: number;
    clusterSize: number;
    topGenres: string[];
    avgRating: number;
  };
  aiExplanation: string;
}

type QuerySettings<TData, TError = Error> = {
  query?: Omit<UseQueryOptions<TData, TError>, "queryFn">;
};

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const body = await response.json();

  if (!response.ok) {
    throw body as ApiError;
  }

  return body as T;
}

export const getSearchMoviesQueryKey = ({ q }: { q: string }): QueryKey => [
  "/api/movies/search",
  q,
];

export function useSearchMovies(
  { q }: { q: string },
  options?: QuerySettings<Movie[], ApiError>,
) {
  return useQuery<Movie[], ApiError>({
    queryKey: getSearchMoviesQueryKey({ q }),
    queryFn: () => request<Movie[]>(`/api/movies/search?q=${encodeURIComponent(q)}`),
    ...options?.query,
  });
}

export function useGetStats(options?: QuerySettings<DatasetStats>) {
  return useQuery<DatasetStats>({
    queryKey: ["/api/stats"],
    queryFn: () => request<DatasetStats>("/api/stats"),
    ...options?.query,
  });
}

export function useGetRecommendations() {
  return useMutation<RecommendationResult, ApiError, { data: RecommendationInput }>({
    mutationFn: ({ data }) =>
      request<RecommendationResult>("/api/recommendations", {
        method: "POST",
        body: JSON.stringify(data),
      }),
  });
}

export function useGetClusterPlot() {
  return useQuery<VisualizationImage>({
    queryKey: ["/api/visualization/cluster-plot"],
    queryFn: () => request<VisualizationImage>("/api/visualization/cluster-plot"),
  });
}

export function useGetElbowPlot() {
  return useQuery<VisualizationImage>({
    queryKey: ["/api/visualization/elbow-plot"],
    queryFn: () => request<VisualizationImage>("/api/visualization/elbow-plot"),
  });
}
