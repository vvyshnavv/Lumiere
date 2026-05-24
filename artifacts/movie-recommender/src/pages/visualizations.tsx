import { useGetClusterPlot, useGetElbowPlot } from "@/lib/api-client";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { BarChart2, TrendingDown } from "lucide-react";

export function Visualizations() {
  const { data: clusterPlot, isLoading: isClusterLoading } = useGetClusterPlot();
  const { data: elbowPlot, isLoading: isElbowLoading } = useGetElbowPlot();

  return (
    <div className="container py-12 px-4 md:px-6 max-w-6xl mx-auto space-y-12">
      <div className="space-y-4 text-center max-w-3xl mx-auto">
        <h1 className="text-3xl md:text-5xl font-serif font-bold text-foreground">Model Topography</h1>
        <p className="text-lg text-muted-foreground">
          Visualizing the high-dimensional geometry of cinematic preferences mapped by our K-Means algorithm.
        </p>
      </div>

      <div className="grid lg:grid-cols-2 gap-8">
        <Card className="bg-card border-border overflow-hidden">
          <CardHeader className="bg-secondary/30 border-b border-border pb-6">
            <div className="flex items-center gap-3 mb-2">
              <div className="bg-primary/20 p-2 rounded-lg">
                <BarChart2 className="h-5 w-5 text-primary" />
              </div>
              <CardTitle className="text-xl font-serif">Cluster Distribution</CardTitle>
            </div>
            <CardDescription className="text-sm text-muted-foreground leading-relaxed mt-2">
              {clusterPlot?.description || "Visualizing how movies group together based on user ratings and genres. Each point is a movie, mapped to a 2D space."}
            </CardDescription>
          </CardHeader>
          <CardContent className="p-6">
            {isClusterLoading ? (
              <Skeleton className="w-full aspect-[4/3] rounded-xl bg-secondary/50" />
            ) : clusterPlot ? (
              <div className="rounded-xl overflow-hidden border border-border/50 bg-white/5 relative group">
                <img 
                  src={`data:image/png;base64,${clusterPlot.image}`} 
                  alt={clusterPlot.title}
                  className="w-full h-auto object-contain mix-blend-screen opacity-90 transition-opacity group-hover:opacity-100"
                />
              </div>
            ) : (
              <div className="w-full aspect-[4/3] rounded-xl bg-secondary/30 flex items-center justify-center text-muted-foreground">
                Visualization unavailable
              </div>
            )}
          </CardContent>
        </Card>

        <Card className="bg-card border-border overflow-hidden">
          <CardHeader className="bg-secondary/30 border-b border-border pb-6">
            <div className="flex items-center gap-3 mb-2">
              <div className="bg-primary/20 p-2 rounded-lg">
                <TrendingDown className="h-5 w-5 text-primary" />
              </div>
              <CardTitle className="text-xl font-serif">Elbow Method</CardTitle>
            </div>
            <CardDescription className="text-sm text-muted-foreground leading-relaxed mt-2">
              {elbowPlot?.description || "Determining the optimal number of clusters. The 'elbow' point indicates where adding more clusters yields diminishing returns in variance reduction."}
            </CardDescription>
          </CardHeader>
          <CardContent className="p-6">
            {isElbowLoading ? (
              <Skeleton className="w-full aspect-[4/3] rounded-xl bg-secondary/50" />
            ) : elbowPlot ? (
              <div className="rounded-xl overflow-hidden border border-border/50 bg-white/5 relative group">
                <img 
                  src={`data:image/png;base64,${elbowPlot.image}`} 
                  alt={elbowPlot.title}
                  className="w-full h-auto object-contain mix-blend-screen opacity-90 transition-opacity group-hover:opacity-100"
                />
              </div>
            ) : (
              <div className="w-full aspect-[4/3] rounded-xl bg-secondary/30 flex items-center justify-center text-muted-foreground">
                Visualization unavailable
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
