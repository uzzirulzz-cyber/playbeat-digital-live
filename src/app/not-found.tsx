import Link from "next/link";

export default function NotFound() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center gap-4 bg-background px-4 text-center">
      <p className="text-6xl font-bold text-primary">404</p>
      <p className="text-sm text-muted-foreground">
        This page does not exist in the PlayBeat Admin Console.
      </p>
      <Link
        href="/"
        className="rounded-lg border border-border px-4 py-2 text-sm text-foreground/90 hover:bg-accent"
      >
        Back to dashboard
      </Link>
    </div>
  );
}
