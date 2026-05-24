import { Link, useLocation } from "wouter";
import { Film, BarChart2 } from "lucide-react";

export function Layout({ children }: { children: React.ReactNode }) {
  const [location] = useLocation();

  return (
    <div className="min-h-screen flex flex-col bg-background text-foreground dark">
      <header className="sticky top-0 z-50 w-full border-b border-border/40 bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
        <div className="container mx-auto flex h-16 items-center px-4 justify-between">
          <Link href="/" className="flex items-center gap-2 transition-opacity hover:opacity-80">
            <div className="bg-primary p-1.5 rounded-md text-primary-foreground">
              <Film className="h-5 w-5" />
            </div>
            <span className="font-serif text-xl font-bold text-foreground">Lumière</span>
          </Link>

          <nav className="flex items-center gap-6 text-sm font-medium">
            <Link 
              href="/" 
              className={`transition-colors hover:text-foreground/80 ${location === "/" ? "text-foreground" : "text-foreground/60"}`}
            >
              Discover
            </Link>
            <Link 
              href="/visualizations" 
              className={`flex items-center gap-2 transition-colors hover:text-foreground/80 ${location === "/visualizations" ? "text-foreground" : "text-foreground/60"}`}
            >
              <BarChart2 className="h-4 w-4" />
              <span>Visualizations</span>
            </Link>
          </nav>
        </div>
      </header>

      <main className="flex-1">
        {children}
      </main>
      
      <footer className="border-t py-8 md:py-12 mt-auto">
        <div className="container mx-auto px-4 flex flex-col md:flex-row justify-between items-center gap-4 text-sm text-muted-foreground">
          <div className="flex items-center gap-2">
            <Film className="h-4 w-4" />
            <span className="font-serif font-bold text-foreground">Lumière</span>
            <span>&copy; {new Date().getFullYear()}</span>
          </div>
          <p>Powered by K-Means Clustering</p>
        </div>
      </footer>
    </div>
  );
}
