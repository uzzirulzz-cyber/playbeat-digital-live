"use client";

import { useEffect, useState, Suspense } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import {
  adminLogin,
  adminLoginWithIdToken,
  getToken,
  FIREBASE_BRIDGE_URL,
  BRIDGE_ORIGIN,
} from "@/lib/admin-api";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { ErrorBanner } from "@/components/admin/ui";
import { Chrome } from "lucide-react";

function LoginForm() {
  const router = useRouter();
  const params = useSearchParams();
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [fbBusy, setFbBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (getToken()) {
      router.replace("/");
    }
  }, [router]);

  function firebaseSignIn() {
    setFbBusy(true);
    setError("");
    let poll: ReturnType<typeof setInterval> | undefined;
    const handler = (ev: MessageEvent) => {
      if (ev.origin !== BRIDGE_ORIGIN) return;
      const d = ev.data as { type?: string; idToken?: string };
      if (d && d.type === "pb_admin_firebase_token" && d.idToken) {
        window.removeEventListener("message", handler);
        if (poll) clearInterval(poll);
        adminLoginWithIdToken(d.idToken)
          .then(() => router.replace("/"))
          .catch((e: any) => {
            setError(e?.message || "Firebase sign-in rejected.");
            setFbBusy(false);
          });
      }
    };
    window.addEventListener("message", handler);
    const w = window.open(
      FIREBASE_BRIDGE_URL,
      "pb_admin_firebase",
      "width=470,height=660"
    );
    if (!w) {
      window.removeEventListener("message", handler);
      setFbBusy(false);
      setError("Popup blocked — allow popups for this site and try again.");
      return;
    }
    poll = setInterval(() => {
      if (w.closed) {
        clearInterval(poll);
        window.removeEventListener("message", handler);
        setFbBusy(false);
      }
    }, 800);
  }

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      await adminLogin(password.trim());
      router.replace("/");
    } catch (err: any) {
      setError(err?.message || "Sign-in failed.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="flex min-h-screen w-full items-center justify-center bg-background px-4 py-10">
      <div className="w-full max-w-[450px]">
        <Card className="border-border shadow-lg">
          <div className="p-7 sm:p-8">
            <div className="mb-4 flex justify-center">
              <span className="flex h-11 w-11 items-center justify-center rounded-xl bg-primary text-[17px] font-bold text-primary-foreground">
                PB
              </span>
            </div>
            <p className="text-center text-lg font-bold text-foreground">
              PlayBeat Admin Console
            </p>
            <p className="mb-6 mt-1 text-center text-sm text-muted-foreground">
              Welcome to admin.playbeat.digital — merchant access only.
            </p>
            {params.get("expired") ? (
              <div className="mb-4 rounded-md border border-warning/40 bg-lightwarning px-3 py-2 text-xs text-warning">
                Session expired or missing — sign in again.
              </div>
            ) : null}
            <ErrorBanner message={error} />
            <Button
              type="button"
              variant="outline"
              disabled={fbBusy || busy}
              onClick={firebaseSignIn}
              className="mt-4 w-full rounded-md border-border text-foreground/90 hover:bg-lightprimary hover:text-primary"
            >
              <Chrome className="h-4 w-4 text-primary" />
              {fbBusy ? "Waiting for Firebase sign-in…" : "Sign in with Google (passwordless)"}
            </Button>
            <div className="my-5 flex items-center gap-3">
              <span className="h-px flex-1 bg-border" />
              <span className="text-[10px] uppercase tracking-wider text-muted-foreground">
                or password
              </span>
              <span className="h-px flex-1 bg-border" />
            </div>
            <form onSubmit={submit} className="space-y-5">
              <div>
                <Label htmlFor="admin-password" className="mb-2 block font-medium">
                  Admin password
                </Label>
                <Input
                  id="admin-password"
                  type="password"
                  autoComplete="current-password"
                  autoFocus
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Enter your admin password"
                  className="h-10 rounded-xl"
                />
              </div>
              <Button type="submit" disabled={busy || !password} className="h-10 w-full rounded-md">
                {busy ? "Signing in…" : "Sign In"}
              </Button>
              <p className="text-center text-[11px] leading-relaxed text-muted-foreground">
                Passwordless sign-in uses your Firebase Google account and only works
                for emails allow-listed under Integrations → Admin access.
              </p>
            </form>
          </div>
        </Card>
      </div>
    </div>
  );
}

export default function LoginPage() {
  return (
    <Suspense fallback={null}>
      <LoginForm />
    </Suspense>
  );
}
