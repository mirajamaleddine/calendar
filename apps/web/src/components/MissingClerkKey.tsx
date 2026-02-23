import { AlertTriangle } from "lucide-react";

export default function MissingClerkKey() {
  return (
    <div className="flex min-h-screen items-center justify-center bg-background px-6">
      <div className="max-w-md rounded-xl border border-destructive/40 bg-destructive/5 p-8 text-center">
        <div className="mb-4 inline-flex rounded-full bg-destructive/10 p-3">
          <AlertTriangle className="size-6 text-destructive" />
        </div>
        <h1 className="mb-2 text-lg font-semibold">Missing Clerk key</h1>
        <p className="mb-4 text-sm text-muted-foreground">
          <code className="rounded bg-muted px-1.5 py-0.5 text-xs font-mono">
            VITE_CLERK_PUBLISHABLE_KEY
          </code>{" "}
          is not set. Add it to your{" "}
          <code className="rounded bg-muted px-1.5 py-0.5 text-xs font-mono">
            apps/web/.env
          </code>{" "}
          file to enable authentication.
        </p>
        <p className="text-xs text-muted-foreground">
          Get your key from the{" "}
          <a
            href="https://dashboard.clerk.com"
            target="_blank"
            rel="noopener noreferrer"
            className="underline underline-offset-4 transition-colors hover:text-foreground"
          >
            Clerk Dashboard
          </a>
          .
        </p>
      </div>
    </div>
  );
}
