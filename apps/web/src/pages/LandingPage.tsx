import { useNavigate } from "react-router-dom";
import { CalendarDays, Sparkles, Zap } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";

const FEATURES = [
  {
    icon: Sparkles,
    title: "AI-Powered Parsing",
    description:
      'Type "Team standup tomorrow at 9am for 30 minutes" and watch it become a structured event instantly.',
  },
  {
    icon: CalendarDays,
    title: "Smart Scheduling",
    description:
      "See your week at a glance. Events are organized and easy to manage across any time zone.",
  },
  {
    icon: Zap,
    title: "Instant Actions",
    description:
      "Create, edit, and delete events without friction. Keyboard-first, always fast.",
  },
] as const;

export default function LandingPage() {
  const navigate = useNavigate();

  return (
    <div className="flex min-h-screen flex-col bg-background">
      {/* Nav */}
      <header className="sticky top-0 z-50 border-b border-border/50 bg-background/80 backdrop-blur-sm">
        <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-6">
          <div className="flex items-center gap-2">
            <CalendarDays className="size-5 text-primary" />
            <span className="font-semibold tracking-tight">Chronos</span>
          </div>
          <Button size="sm" onClick={() => navigate("/app")}>
            Open App
          </Button>
        </div>
      </header>

      {/* Hero */}
      <main className="flex flex-1 flex-col items-center justify-center px-6 py-24 text-center">
        <Badge variant="secondary" className="mb-6">
          <Sparkles className="mr-1 size-3" />
          AI-powered scheduling
        </Badge>

        <h1 className="mb-6 max-w-3xl text-5xl font-bold tracking-tight sm:text-6xl">
          Schedule smarter with{" "}
          <span className="bg-gradient-to-r from-violet-400 to-cyan-400 bg-clip-text text-transparent">
            AI
          </span>
        </h1>

        <p className="mb-10 max-w-xl text-lg text-muted-foreground">
          Describe your events in plain English. Chronos parses your intent and
          creates perfectly structured calendar entries in seconds.
        </p>

        <div className="flex flex-col gap-3 sm:flex-row">
          <Button size="lg" onClick={() => navigate("/app")}>
            Get Started
          </Button>
          <Button size="lg" variant="outline">
            View Demo
          </Button>
        </div>

        {/* Feature cards */}
        <div className="mt-24 grid max-w-4xl gap-6 sm:grid-cols-3">
          {FEATURES.map(({ icon: Icon, title, description }) => (
            <div
              key={title}
              className="rounded-xl border border-border bg-card p-6 text-left transition-colors hover:border-border/80 hover:bg-card/80"
            >
              <div className="mb-4 inline-flex rounded-lg bg-accent p-2.5">
                <Icon className="size-5 text-accent-foreground" />
              </div>
              <h3 className="mb-2 font-semibold">{title}</h3>
              <p className="text-sm text-muted-foreground">{description}</p>
            </div>
          ))}
        </div>
      </main>

      {/* Footer */}
      <footer className="border-t border-border/50 py-6 text-center text-sm text-muted-foreground">
        © {new Date().getFullYear()} Chronos. Built with FastAPI + React.
      </footer>
    </div>
  );
}
