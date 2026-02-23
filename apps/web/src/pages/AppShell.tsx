import { UserButton } from "@clerk/clerk-react";
import { CalendarDays, LayoutDashboard, Settings, Sparkles } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Separator } from "@/components/ui/separator";
import { Badge } from "@/components/ui/badge";

const NAV_ITEMS = [
  { icon: LayoutDashboard, label: "Dashboard", active: true },
  { icon: CalendarDays, label: "Calendar", active: false },
  { icon: Settings, label: "Settings", active: false },
] as const;

function Sidebar() {
  return (
    <aside className="flex h-full w-60 shrink-0 flex-col border-r border-border bg-card">
      {/* Logo */}
      <div className="flex h-16 items-center gap-2 border-b border-border px-4">
        <CalendarDays className="size-5 text-primary" />
        <span className="font-semibold tracking-tight">Chronos</span>
        <Badge variant="secondary" className="ml-auto text-[10px]">
          Beta
        </Badge>
      </div>

      {/* Navigation */}
      <nav className="flex-1 space-y-1 p-3">
        {NAV_ITEMS.map(({ icon: Icon, label, active }) => (
          <Button
            key={label}
            variant="ghost"
            className={`w-full justify-start gap-3 ${
              active
                ? "bg-accent text-accent-foreground hover:bg-accent"
                : "text-muted-foreground"
            }`}
          >
            <Icon className="size-4" />
            {label}
          </Button>
        ))}
      </nav>

      <Separator />

      {/* AI Composer CTA */}
      <div className="p-3">
        <Button className="w-full gap-2" size="sm">
          <Sparkles className="size-3.5" />
          New AI Event
        </Button>
      </div>
    </aside>
  );
}

function EventsEmptyState() {
  return (
    <div className="flex flex-col items-center justify-center gap-4 py-24 text-center">
      <div className="rounded-full border border-border bg-muted p-5">
        <CalendarDays className="size-8 text-muted-foreground" />
      </div>
      <div>
        <p className="font-semibold">No events yet</p>
        <p className="mt-1 text-sm text-muted-foreground">
          Use the AI composer to create your first event.
        </p>
      </div>
      <Button variant="outline" size="sm" className="gap-2">
        <Sparkles className="size-3.5" />
        Create with AI
      </Button>
    </div>
  );
}

function TopBar() {
  return (
    <div className="flex h-16 items-center justify-between border-b border-border px-6">
      <div>
        <h1 className="text-lg font-semibold">Dashboard</h1>
        <p className="text-xs text-muted-foreground">
          {new Date().toLocaleDateString("en-US", {
            weekday: "long",
            year: "numeric",
            month: "long",
            day: "numeric",
          })}
        </p>
      </div>
      <div className="flex items-center gap-3">
        <Button variant="outline" size="sm" className="gap-2">
          <Sparkles className="size-3.5" />
          AI Parse
        </Button>
        <Button size="sm">+ New Event</Button>

        <Separator orientation="vertical" className="h-6" />

        {/* Clerk UserButton — avatar + profile/sign-out popup */}
        <UserButton
          afterSignOutUrl="/"
          appearance={{
            elements: {
              avatarBox: "size-8 rounded-full ring-1 ring-border transition-opacity hover:opacity-80",
            },
          }}
        />
      </div>
    </div>
  );
}

export default function AppShell() {
  return (
    <div className="flex h-screen overflow-hidden bg-background">
      <Sidebar />

      <div className="flex flex-1 flex-col overflow-hidden">
        <TopBar />

        <main className="flex-1 overflow-y-auto p-6">
          <EventsEmptyState />
        </main>
      </div>
    </div>
  );
}
