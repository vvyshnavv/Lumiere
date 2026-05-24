import { useState } from "react";
import { useLocation } from "wouter";
import { Search, Film, Star, Database, Activity, GitCommit, SearchIcon } from "lucide-react";
import { useSearchMovies, useGetStats, getSearchMoviesQueryKey } from "@/lib/api-client";
import { useDebounce } from "@/hooks/use-debounce";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { Badge } from "@/components/ui/badge";

export function Home() {
  const [, setLocation] = useLocation();
  const [query, setQuery] = useState("");
  const [isFocused, setIsFocused] = useState(false);
  const debouncedQuery = useDebounce(query, 300);

  const { data: searchResults, isLoading: isSearching } = useSearchMovies(
    { q: debouncedQuery },
    { query: { enabled: debouncedQuery.length > 2, queryKey: getSearchMoviesQueryKey({ q: debouncedQuery }) } }
  );

  const { data: stats, isLoading: isStatsLoading } = useGetStats({ query: { queryKey: ["stats"] } });

  const handleMovieSelect = (title: string) => {
    setLocation(`/recommendations?movie=${encodeURIComponent(title)}`);
  };

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim()) {
      handleMovieSelect(query.trim());
    }
  };

  return (
    <div className="flex flex-col min-h-[calc(100vh-4rem)]">
      {/* Hero Section */}
      <section className="relative w-full py-24 md:py-32 lg:py-48 flex items-center justify-center">
        <div className="absolute inset-0 z-0 bg-[radial-gradient(circle_at_top_right,rgba(245,197,24,0.1),transparent_50%)]" />
        <div className="absolute inset-0 z-0 bg-[radial-gradient(circle_at_bottom_left,rgba(30,41,59,0.5),transparent_50%)]" />
        
        <div className="container px-4 md:px-6 relative z-10 flex flex-col items-center text-center space-y-8">
          <div className="space-y-4 max-w-3xl">
            <h1 className="text-4xl md:text-6xl lg:text-7xl font-serif font-bold tracking-tight text-white drop-shadow-sm">
              Discover cinema,<br />
              <span className="text-primary italic">engineered by data.</span>
            </h1>
            <p className="text-lg md:text-xl text-muted-foreground max-w-2xl mx-auto font-light">
              Lumière uses machine learning to understand the subtle patterns in film genres and ratings, finding the perfect match for your taste.
            </p>
          </div>

          <div className="w-full max-w-2xl relative">
            <form onSubmit={handleSearchSubmit} className="relative group">
              <div className={`absolute -inset-0.5 bg-gradient-to-r from-primary/50 to-primary/30 rounded-xl blur opacity-0 transition duration-500 group-hover:opacity-100 ${isFocused ? 'opacity-100' : ''}`}></div>
              <div className="relative flex items-center bg-card border border-border rounded-xl shadow-2xl focus-within:ring-2 focus-within:ring-primary focus-within:border-primary transition-all">
                <div className="pl-4 text-muted-foreground">
                  <SearchIcon className="h-6 w-6" />
                </div>
                <Input
                  type="text"
                  placeholder="Enter a movie title (e.g. Toy Story, The Matrix)..."
                  className="w-full border-0 bg-transparent h-16 text-lg focus-visible:ring-0 px-4 placeholder:text-muted-foreground/60"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  onFocus={() => setIsFocused(true)}
                  onBlur={() => setTimeout(() => setIsFocused(false), 200)}
                />
                <button type="submit" className="bg-primary text-primary-foreground h-16 px-8 font-medium text-lg hover:bg-primary/90 transition-colors">
                  Analyze
                </button>
              </div>
            </form>

            {/* Search Suggestions */}
            {isFocused && debouncedQuery.length > 2 && (
              <div className="absolute top-full left-0 right-0 mt-2 bg-card border border-border rounded-xl shadow-2xl overflow-hidden z-50 animate-in slide-in-from-top-2">
                {isSearching ? (
                  <div className="p-4 space-y-3">
                    <Skeleton className="h-10 w-full" />
                    <Skeleton className="h-10 w-full" />
                    <Skeleton className="h-10 w-full" />
                  </div>
                ) : searchResults && searchResults.length > 0 ? (
                  <ul className="max-h-[300px] overflow-auto py-2">
                    {searchResults.map((movie) => (
                      <li key={movie.movieId}>
                        <button
                          className="w-full text-left px-4 py-3 hover:bg-secondary/50 flex items-start gap-3 transition-colors"
                          onMouseDown={() => handleMovieSelect(movie.title)}
                        >
                          <div className="mt-1 bg-secondary rounded p-1.5 text-muted-foreground">
                            <Film className="h-4 w-4" />
                          </div>
                          <div>
                            <div className="font-medium text-foreground">{movie.title}</div>
                            <div className="text-sm text-muted-foreground line-clamp-1">{movie.genres.replace(/\|/g, ', ')}</div>
                          </div>
                        </button>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <div className="p-6 text-center text-muted-foreground">
                    No movies found matching "{debouncedQuery}"
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </section>

      {/* Stats Section */}
      <section className="w-full py-16 bg-card/30 border-y border-border/50">
        <div className="container px-4 md:px-6">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {isStatsLoading ? (
              Array(4).fill(0).map((_, i) => (
                <Card key={i} className="bg-card/50 border-border/50 backdrop-blur-sm">
                  <CardHeader className="pb-2">
                    <Skeleton className="h-4 w-24" />
                  </CardHeader>
                  <CardContent>
                    <Skeleton className="h-8 w-16 mb-2" />
                    <Skeleton className="h-3 w-32" />
                  </CardContent>
                </Card>
              ))
            ) : stats ? (
              <>
                <Card className="bg-card/50 border-border/50 backdrop-blur-sm hover:border-primary/50 transition-colors group">
                  <CardHeader className="pb-2 flex flex-row items-center justify-between space-y-0">
                    <CardTitle className="text-sm font-medium text-muted-foreground">Dataset Volume</CardTitle>
                    <Database className="h-4 w-4 text-muted-foreground group-hover:text-primary transition-colors" />
                  </CardHeader>
                  <CardContent>
                    <div className="text-3xl font-serif font-bold">{stats.totalMovies.toLocaleString()}</div>
                    <p className="text-xs text-muted-foreground mt-1 text-primary/80 font-medium">
                      Movies processed
                    </p>
                  </CardContent>
                </Card>
                <Card className="bg-card/50 border-border/50 backdrop-blur-sm hover:border-primary/50 transition-colors group">
                  <CardHeader className="pb-2 flex flex-row items-center justify-between space-y-0">
                    <CardTitle className="text-sm font-medium text-muted-foreground">User Interactions</CardTitle>
                    <Activity className="h-4 w-4 text-muted-foreground group-hover:text-primary transition-colors" />
                  </CardHeader>
                  <CardContent>
                    <div className="text-3xl font-serif font-bold">{stats.totalRatings.toLocaleString()}</div>
                    <p className="text-xs text-muted-foreground mt-1">
                      Total ratings analyzed
                    </p>
                  </CardContent>
                </Card>
                <Card className="bg-card/50 border-border/50 backdrop-blur-sm hover:border-primary/50 transition-colors group">
                  <CardHeader className="pb-2 flex flex-row items-center justify-between space-y-0">
                    <CardTitle className="text-sm font-medium text-muted-foreground">Topology</CardTitle>
                    <GitCommit className="h-4 w-4 text-muted-foreground group-hover:text-primary transition-colors" />
                  </CardHeader>
                  <CardContent>
                    <div className="text-3xl font-serif font-bold">{stats.numClusters}</div>
                    <p className="text-xs text-muted-foreground mt-1">
                      Distinct taste clusters identified
                    </p>
                  </CardContent>
                </Card>
                <Card className="bg-card/50 border-border/50 backdrop-blur-sm hover:border-primary/50 transition-colors group">
                  <CardHeader className="pb-2 flex flex-row items-center justify-between space-y-0">
                    <CardTitle className="text-sm font-medium text-muted-foreground">Global Quality</CardTitle>
                    <Star className="h-4 w-4 text-muted-foreground group-hover:text-primary transition-colors" />
                  </CardHeader>
                  <CardContent>
                    <div className="text-3xl font-serif font-bold">{stats.avgRating.toFixed(2)}</div>
                    <p className="text-xs text-muted-foreground mt-1">
                      Average rating out of 5.0
                    </p>
                  </CardContent>
                </Card>
              </>
            ) : null}
          </div>
        </div>
      </section>

      {/* How it Works Section */}
      <section className="w-full py-16 md:py-24">
        <div className="container px-4 md:px-6 max-w-5xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="text-3xl md:text-4xl font-serif font-bold">The Science of Curation</h2>
            <div className="mt-4 h-1 w-24 bg-primary mx-auto rounded-full"></div>
          </div>
          
          <div className="grid md:grid-cols-2 gap-12 items-center">
            <div className="space-y-6 text-muted-foreground leading-relaxed">
              <p>
                Lumière relies on a sophisticated <strong>K-Means clustering algorithm</strong>. Rather than just matching genres, our system maps every movie into a multi-dimensional space based on user rating patterns, genres, and popularity.
              </p>
              <p>
                The algorithm discovers natural groupings — or <em>clusters</em> — in the data. Movies that belong to the same cluster share profound similarities in how audiences perceive them, uncovering hidden connections that go beyond simple categorization.
              </p>
              <p>
                When you search for a film, we locate its exact coordinate in this space. Using <strong>Cosine Similarity</strong>, we measure the geometric angle between your movie and others in its cluster to find its absolute closest neighbors. The result is a precise, mathematically verified recommendation tailored to your input.
              </p>
            </div>
            
            <div className="bg-card border border-border p-8 rounded-2xl relative overflow-hidden group">
              <div className="absolute top-0 right-0 p-4 opacity-10 group-hover:opacity-20 transition-opacity">
                <GitCommit className="h-48 w-48 text-primary" />
              </div>
              <h3 className="text-xl font-bold font-serif mb-4 text-foreground relative z-10">Data Characteristics</h3>
              <ul className="space-y-4 relative z-10">
                <li className="flex items-center gap-3 border-b border-border/50 pb-4">
                  <div className="h-8 w-8 rounded-full bg-secondary flex items-center justify-center text-primary font-bold">1</div>
                  <div>
                    <div className="font-medium text-foreground">Vectorization</div>
                    <div className="text-sm text-muted-foreground">Genres and ratings converted to numerical features</div>
                  </div>
                </li>
                <li className="flex items-center gap-3 border-b border-border/50 pb-4">
                  <div className="h-8 w-8 rounded-full bg-secondary flex items-center justify-center text-primary font-bold">2</div>
                  <div>
                    <div className="font-medium text-foreground">Centroid Initialization</div>
                    <div className="text-sm text-muted-foreground">Algorithm finds optimal center points for clusters</div>
                  </div>
                </li>
                <li className="flex items-center gap-3">
                  <div className="h-8 w-8 rounded-full bg-secondary flex items-center justify-center text-primary font-bold">3</div>
                  <div>
                    <div className="font-medium text-foreground">Distance Computation</div>
                    <div className="text-sm text-muted-foreground">Cosine similarity ranks nearest neighbors</div>
                  </div>
                </li>
              </ul>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
