import { useEffect } from "react";
import { useLocation, Link } from "wouter";
import { useGetRecommendations } from "@/lib/api-client";
import { ArrowLeft, Star, Film, TrendingUp, Info, Activity } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { Progress } from "@/components/ui/progress";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";

export function Recommendations() {
  const [location] = useLocation();
  const searchParams = new URLSearchParams(window.location.search);
  const movieTitle = searchParams.get("movie");

  const { mutate: getRecommendations, data: result, isPending, error } = useGetRecommendations();

  useEffect(() => {
    if (movieTitle) {
      getRecommendations({ data: { movieTitle, numRecommendations: 5 } });
    }
  }, [movieTitle, getRecommendations]);

  if (!movieTitle) {
    return (
      <div className="container py-24 flex flex-col items-center text-center space-y-6">
        <Film className="h-16 w-16 text-muted-foreground/50" />
        <h2 className="text-2xl font-serif">No movie selected</h2>
        <p className="text-muted-foreground">Please search for a movie to get recommendations.</p>
        <Link href="/" className="bg-primary text-primary-foreground px-6 py-2 rounded-md font-medium hover:bg-primary/90">
          Return to Search
        </Link>
      </div>
    );
  }

  return (
    <div className="container py-8 px-4 md:px-6 max-w-6xl mx-auto space-y-8 animate-in fade-in duration-500">
      <Link href="/" className="inline-flex items-center text-sm font-medium text-muted-foreground hover:text-foreground transition-colors">
        <ArrowLeft className="mr-2 h-4 w-4" /> Back to Search
      </Link>

      {error ? (
        <Alert variant="destructive" className="bg-destructive/10 border-destructive/20 text-destructive-foreground">
          <Info className="h-4 w-4" />
          <AlertTitle>Analysis Failed</AlertTitle>
          <AlertDescription>
            {error.error || "Could not find recommendations for this movie. It may not exist in our dataset."}
          </AlertDescription>
        </Alert>
      ) : isPending || !result ? (
        <div className="space-y-8">
          <div className="space-y-4">
            <Skeleton className="h-8 w-64" />
            <Skeleton className="h-32 w-full" />
          </div>
          <div className="grid md:grid-cols-3 gap-8">
            <div className="md:col-span-2 space-y-4">
              <Skeleton className="h-8 w-48" />
              {[1, 2, 3, 4, 5].map((i) => (
                <Skeleton key={i} className="h-24 w-full" />
              ))}
            </div>
            <div className="space-y-4">
              <Skeleton className="h-64 w-full" />
              <Skeleton className="h-48 w-full" />
            </div>
          </div>
        </div>
      ) : (
        <div className="grid md:grid-cols-3 gap-8 items-start">
          {/* Main Content Area */}
          <div className="md:col-span-2 space-y-8">
            {/* Input Movie */}
            <section className="space-y-4">
              <h2 className="text-sm font-bold tracking-wider text-primary uppercase flex items-center gap-2">
                <Activity className="h-4 w-4" /> Target Node
              </h2>
              <Card className="bg-card border-primary/20 shadow-lg relative overflow-hidden">
                <div className="absolute top-0 right-0 w-32 h-32 bg-primary/5 rounded-full blur-3xl" />
                <CardHeader>
                  <div className="flex justify-between items-start">
                    <div>
                      <CardTitle className="text-3xl font-serif text-foreground">{result.inputMovie.title}</CardTitle>
                      <CardDescription className="flex flex-wrap gap-2 mt-3">
                        {result.inputMovie.genres.split('|').map(genre => (
                          <Badge key={genre} variant="secondary" className="bg-secondary/50 hover:bg-secondary border-transparent">
                            {genre}
                          </Badge>
                        ))}
                      </CardDescription>
                    </div>
                    <div className="flex flex-col items-end text-right gap-2">
                      <div className="flex items-center text-primary font-bold text-xl bg-primary/10 px-3 py-1 rounded-lg border border-primary/20">
                        <Star className="mr-1 h-5 w-5 fill-primary" />
                        {result.inputMovie.avgRating.toFixed(1)}
                      </div>
                      <span className="text-xs text-muted-foreground">{result.inputMovie.numRatings.toLocaleString()} ratings</span>
                    </div>
                  </div>
                </CardHeader>
              </Card>
            </section>

            {/* Recommendations List */}
            <section className="space-y-4">
              <h2 className="text-sm font-bold tracking-wider text-muted-foreground uppercase flex items-center gap-2">
                <TrendingUp className="h-4 w-4" /> Nearest Neighbors
              </h2>
              <div className="space-y-4">
                {result.recommendations.map((rec, idx) => (
                  <Card key={rec.movieId} className="bg-card/50 border-border/50 hover:bg-card hover:border-primary/30 transition-all duration-300 group overflow-hidden relative">
                    <div className="absolute left-0 top-0 bottom-0 w-1 bg-gradient-to-b from-primary/50 to-transparent opacity-0 group-hover:opacity-100 transition-opacity" />
                    <CardContent className="p-5">
                      <div className="flex flex-col md:flex-row gap-4 justify-between md:items-center">
                        <div className="space-y-2 flex-1">
                          <div className="flex items-center gap-3">
                            <div className="text-sm font-bold text-muted-foreground w-6 h-6 rounded-full bg-secondary flex items-center justify-center">
                              {rec.rank}
                            </div>
                            <h3 className="text-xl font-medium font-serif text-foreground group-hover:text-primary transition-colors">
                              {rec.title}
                            </h3>
                          </div>
                          <div className="flex flex-wrap gap-2 pl-9">
                            {rec.genres.split('|').map(genre => (
                              <span key={genre} className="text-xs text-muted-foreground bg-secondary/30 px-2 py-0.5 rounded-full border border-border/50">
                                {genre}
                              </span>
                            ))}
                          </div>
                        </div>
                        
                        <div className="flex items-center gap-6 pl-9 md:pl-0">
                          <div className="text-center">
                            <div className="text-sm text-muted-foreground mb-1">Similarity</div>
                            <div className="relative pt-1">
                              <div className="flex mb-1 items-center justify-between w-24">
                                <div>
                                  <span className="text-xs font-semibold inline-block text-primary">
                                    {(rec.similarityScore * 100).toFixed(1)}%
                                  </span>
                                </div>
                              </div>
                              <Progress value={rec.similarityScore * 100} className="h-1.5 w-24 bg-secondary" />
                            </div>
                          </div>
                          
                          <div className="text-right">
                            <div className="text-sm text-muted-foreground mb-1">Rating</div>
                            <div className="flex items-center font-medium text-foreground">
                              <Star className="mr-1 h-3.5 w-3.5 text-primary fill-primary/50" />
                              {rec.avgRating.toFixed(1)}
                            </div>
                          </div>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </section>
          </div>

          {/* Sidebar / Info Panels */}
          <div className="space-y-6 sticky top-24">
            <Card className="bg-card border-border overflow-hidden">
              <div className="h-1 w-full bg-gradient-to-r from-primary to-primary/30" />
              <CardHeader className="pb-3">
                <CardTitle className="text-lg font-serif">Cluster Anatomy</CardTitle>
                <CardDescription>Mathematical profile of Cluster {result.clusterInfo.clusterId}</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-2 gap-4 text-sm">
                  <div className="space-y-1">
                    <span className="text-slate-400 block text-xs uppercase tracking-wider">Cluster Size</span>
                    <span className="font-medium text-lg text-white">{result.clusterInfo.clusterSize} <span className="text-sm text-slate-400 font-normal">nodes</span></span>
                  </div>
                  <div className="space-y-1">
                    <span className="text-slate-400 block text-xs uppercase tracking-wider">Avg Rating</span>
                    <span className="font-medium text-lg text-white flex items-center">
                      <Star className="h-4 w-4 text-primary fill-primary/50 mr-1" />
                      {result.clusterInfo.avgRating.toFixed(2)}
                    </span>
                  </div>
                </div>
                
                <div className="space-y-2 pt-2 border-t border-border/50">
                  <span className="text-slate-400 block text-xs uppercase tracking-wider">Dominant Vectors (Genres)</span>
                  <div className="flex flex-wrap gap-2">
                    {result.clusterInfo.topGenres.map(genre => (
                      <Badge key={genre} variant="outline" className="border-primary/50 text-primary bg-primary/10">
                        {genre}
                      </Badge>
                    ))}
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card className="bg-secondary/30 border-border/50">
              <CardHeader className="pb-3">
                <CardTitle className="text-sm font-bold tracking-wider text-muted-foreground uppercase flex items-center gap-2">
                  <Info className="h-4 w-4" /> Model Insight
                </CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-sm text-muted-foreground leading-relaxed">
                  {result.aiExplanation}
                </p>
              </CardContent>
            </Card>
          </div>
        </div>
      )}
    </div>
  );
}
