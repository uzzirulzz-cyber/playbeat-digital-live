"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { getToken, clearToken } from "@/lib/admin-api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { Sheet, SheetContent, SheetTitle } from "@/components/ui/sheet";
import {
  LayoutDashboard,
  ShoppingCart,
  Boxes,
  Inbox,
  Plug,
  LogOut,
  ExternalLink,
  Search,
  Bell,
  Menu,
  Rocket,
  Store,
  Inbox as InboxIcon,
  ShieldCheck,
} from "lucide-react";

type NavItem = {
  href: string;
  label: string;
  icon: React.ComponentType<{ className?: string }>;
  exact?: boolean;
};

type NavSection = {
  heading?: string;
  items: NavItem[];
};

const NAV_SECTIONS: NavSection[] = [
  {
    heading: "Home",
    items: [{ href: "/", label: "Dashboard", icon: LayoutDashboard, exact: true }],
  },
  {
    heading: "Commerce",
    items: [
      { href: "/orders/", label: "Orders", icon: ShoppingCart },
      { href: "/catalog/", label: "Catalog", icon: Boxes },
    ],
  },
  {
    heading: "Support",
    items: [{ href: "/inquiries/", label: "Inquiries", icon: Inbox }],
  },
  {
    heading: "System",
    items: [{ href: "/integrations/", label: "Integrations", icon: Plug }],
  },
];

const ALL_NAV = NAV_SECTIONS.flatMap((s) => s.items);

function NavList({
  pathname,
  onNavigate,
}: {
  pathname: string;
  onNavigate?: () => void;
}) {
  return (
    <>
      {NAV_SECTIONS.map((section, si) => (
        <div key={si} className={si === 0 ? "" : "mt-6"}>
          {section.heading ? (
            <p className="mb-2 px-3 text-[11px] font-bold uppercase tracking-wide text-muted-foreground/80">
              {section.heading}
            </p>
          ) : null}
          <nav className="space-y-1">
            {section.items.map((item) => {
              const active = item.exact
                ? pathname === "/"
                : pathname.startsWith(item.href);
              const Icon = item.icon;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  onClick={onNavigate}
                  className={
                    "flex items-center gap-3 rounded-lg px-3 py-2.5 text-[15px] transition-colors " +
                    (active
                      ? "bg-lightprimary font-semibold text-primary"
                      : "text-muted-foreground hover:bg-lightprimary hover:text-primary")
                  }
                >
                  <Icon className="h-[21px] w-[21px] shrink-0" />
                  <span className="truncate">{item.label}</span>
                </Link>
              );
            })}
          </nav>
        </div>
      ))}
    </>
  );
}

function SidebarBody({ pathname, onNavigate }: { pathname: string; onNavigate?: () => void }) {
  return (
    <div className="flex h-full flex-col">
      <div className="flex items-center gap-3 px-6 py-5">
        <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-primary font-bold text-primary-foreground">
          PB
        </span>
        <div className="leading-tight">
          <p className="text-[17px] font-bold text-foreground">PlayBeat</p>
          <p className="text-[11px] text-muted-foreground">Admin Console</p>
        </div>
      </div>
      <div className="modernize-scroll flex-1 overflow-y-auto px-6 pb-4">
        <NavList pathname={pathname} onNavigate={onNavigate} />
        <div className="mt-9 overflow-hidden">
          <div className="flex w-full rounded-lg bg-lightprimary p-5">
            <div className="w-full">
              <p className="text-[15px] font-semibold text-foreground">
                Merchant tools
              </p>
              <p className="mt-1 text-xs text-muted-foreground">
                Storefront, catalog and campaign feeds in one place.
              </p>
              <a
                href="https://playbeat.digital/"
                target="_blank"
                rel="noreferrer"
                className="mt-3 inline-flex items-center gap-1.5 whitespace-nowrap rounded-md bg-primary px-3 py-1.5 text-[13px] font-medium text-primary-foreground transition-colors hover:bg-primaryemphasis"
              >
                <Store className="h-3.5 w-3.5" />
                Open storefront
              </a>
            </div>
            <div className="flex shrink-0 items-end pr-1 pl-2">
              <Rocket className="h-10 w-10 text-primary/70" />
            </div>
          </div>
        </div>
      </div>
      <div className="border-t border-sidebar-border px-6 py-3">
        <p className="text-[11px] text-muted-foreground">
          admin.playbeat.digital
        </p>
      </div>
    </div>
  );
}

function HeaderSearch() {
  const [query, setQuery] = useState("");
  const results = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return [];
    return ALL_NAV.filter((n) => n.label.toLowerCase().includes(q)).slice(0, 6);
  }, [query]);

  return (
    <div className="relative hidden w-full max-w-xs md:block">
      <Search className="pointer-events-none absolute left-3 top-1/2 h-[18px] w-[18px] -translate-y-1/2 text-muted-foreground" />
      <Input
        placeholder="Search..."
        className="h-10 rounded-xl bg-input/40 pl-10 text-sm"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
      />
      {query.trim() ? (
        <div className="absolute top-12 z-20 w-full rounded-md border border-border bg-popover p-2 shadow-md">
          {results.length ? (
            results.map((item) => {
              const Icon = item.icon;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  onClick={() => setQuery("")}
                  className="mb-1 flex items-center gap-3 rounded-md bg-input/30 p-2 text-sm font-medium text-foreground last:mb-0 hover:bg-primary/20 hover:text-primary"
                >
                  <Icon className="h-4 w-4" />
                  <div>
                    <p className="text-sm">{item.label}</p>
                    <p className="text-xs text-muted-foreground">{item.href}</p>
                  </div>
                </Link>
              );
            })
          ) : (
            <p className="py-6 text-center text-sm text-muted-foreground">
              Nothing found in the console menu.
            </p>
          )}
        </div>
      ) : null}
    </div>
  );
}

function HeaderNotifications() {
  const items = [
    {
      icon: InboxIcon,
      tint: "bg-lightinfo text-info",
      title: "Review new inquiries",
      sub: "Quote requests and contact forms land here",
      href: "/inquiries/",
    },
    {
      icon: ShoppingCart,
      tint: "bg-lightsuccess text-success",
      title: "Check order verifications",
      sub: "Confirm payments and deliver license keys",
      href: "/orders/",
    },
    {
      icon: ShieldCheck,
      tint: "bg-lightwarning text-warning",
      title: "Integrations health",
      sub: "AdSense, Meta, TikTok and payment rails",
      href: "/integrations/",
    },
  ];
  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <button
          type="button"
          aria-label="Notifications"
          className="relative flex h-10 w-10 items-center justify-center rounded-full text-muted-foreground transition-colors hover:bg-lightprimary hover:text-primary"
        >
          <Bell className="h-5 w-5" />
          <span className="absolute right-2 top-2 h-2 w-2 rounded-full bg-primary" />
        </button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end" className="w-[300px] rounded-md border-border py-5">
        <div className="flex items-center justify-between px-6">
          <p className="text-lg font-semibold">Notifications</p>
          <span className="rounded-full bg-lightprimary px-2 py-0.5 text-[11px] font-semibold text-primary">
            3 feeds
          </span>
        </div>
        <div className="mt-3">
          {items.map((item) => {
            const Icon = item.icon;
            return (
              <DropdownMenuItem key={item.href} asChild>
                <Link
                  href={item.href}
                  className="flex items-center gap-3 px-6 py-3 focus:bg-lightprimary"
                >
                  <span
                    className={
                      "flex h-10 w-10 shrink-0 items-center justify-center rounded-full " +
                      item.tint
                    }
                  >
                    <Icon className="h-5 w-5" />
                  </span>
                  <div className="min-w-0">
                    <p className="truncate text-sm font-medium text-foreground">
                      {item.title}
                    </p>
                    <p className="truncate text-xs text-muted-foreground">
                      {item.sub}
                    </p>
                  </div>
                </Link>
              </DropdownMenuItem>
            );
          })}
        </div>
        <div className="px-6 pt-4">
          <Button variant="outline" className="w-full rounded-md" asChild>
            <Link href="/inquiries/">See everything</Link>
          </Button>
        </div>
      </DropdownMenuContent>
    </DropdownMenu>
  );
}

function HeaderProfile({ onSignOut }: { onSignOut: () => void }) {
  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <button
          type="button"
          aria-label="Account menu"
          className="flex items-center rounded-full transition-colors hover:bg-lightprimary"
        >
          <span className="flex h-9 w-9 items-center justify-center rounded-full bg-primary text-sm font-bold text-primary-foreground">
            PB
          </span>
        </button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end" className="w-[220px] rounded-md pb-4 pt-2">
        <div className="px-4 py-2">
          <p className="text-sm font-semibold text-foreground">Administrator</p>
          <p className="text-xs text-muted-foreground">admin.playbeat.digital</p>
        </div>
        <DropdownMenuSeparator className="my-1" />
        <DropdownMenuItem asChild>
          <Link
            href="/"
            className="flex items-center gap-3 px-4 py-2 text-sm text-muted-foreground hover:bg-lightprimary hover:text-primary"
          >
            <LayoutDashboard className="h-4 w-4" />
            Dashboard
          </Link>
        </DropdownMenuItem>
        <DropdownMenuItem asChild>
          <a
            href="https://playbeat.digital/"
            target="_blank"
            rel="noreferrer"
            className="flex items-center gap-3 px-4 py-2 text-sm text-muted-foreground hover:bg-lightprimary hover:text-primary"
          >
            <ExternalLink className="h-4 w-4" />
            View storefront
          </a>
        </DropdownMenuItem>
        <DropdownMenuSeparator className="my-2" />
        <div className="px-4">
          <Button variant="outline" onClick={onSignOut} className="w-full rounded-md">
            <LogOut className="h-3.5 w-3.5" />
            Logout
          </Button>
        </div>
      </DropdownMenuContent>
    </DropdownMenu>
  );
}

export function AdminShell({
  title,
  children,
}: {
  title: string;
  children: React.ReactNode;
}) {
  const router = useRouter();
  const pathname = usePathname();
  const [ready, setReady] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);

  useEffect(() => {
    if (!getToken()) {
      router.replace("/login/");
      return;
    }
    setReady(true);
  }, [router]);

  function signOut() {
    clearToken();
    router.replace("/login/");
  }

  if (!ready) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-background">
        <div className="h-8 w-8 animate-spin rounded-full border-2 border-primary/30 border-t-primary" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background">
      {/* Desktop sidebar */}
      <aside className="fixed left-0 top-0 z-10 hidden h-screen w-64 border-r border-sidebar-border bg-sidebar lg:block">
        <SidebarBody pathname={pathname} />
      </aside>

      {/* Mobile sidebar */}
      <Sheet open={mobileOpen} onOpenChange={setMobileOpen}>
        <SheetContent side="left" className="w-72 border-sidebar-border bg-sidebar p-0">
          <SheetTitle className="sr-only">Console navigation</SheetTitle>
          <SidebarBody
            pathname={pathname}
            onNavigate={() => setMobileOpen(false)}
          />
        </SheetContent>
      </Sheet>

      {/* Main column */}
      <div className="flex min-h-screen flex-col lg:pl-64">
        <header
          className={
            "sticky top-0 z-20 border-b border-border bg-background/95 backdrop-blur transition-shadow"
          }
        >
          <div className="flex items-center justify-between gap-4 px-4 py-3 sm:px-6">
            <div className="flex items-center gap-3">
              <button
                type="button"
                aria-label="Open navigation"
                onClick={() => setMobileOpen(true)}
                className="flex h-10 w-10 items-center justify-center rounded-full text-muted-foreground transition-colors hover:bg-lightprimary hover:text-primary lg:hidden"
              >
                <Menu className="h-5 w-5" />
              </button>
              <HeaderSearch />
            </div>
            <div className="flex items-center gap-1">
              <HeaderNotifications />
              <HeaderProfile onSignOut={signOut} />
            </div>
          </div>
        </header>

        <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-6 sm:px-6">
          <h1 className="mb-5 text-[22px] font-bold text-foreground">{title}</h1>
          {children}
        </main>

        <footer className="border-t border-border px-6 py-4">
          <div className="mx-auto flex w-full max-w-7xl flex-wrap items-center justify-between gap-2 text-xs text-muted-foreground">
            <p>
              Design &amp; Developed by Playbeat Digital
            </p>
            <p className="flex gap-4">
              <span>admin.playbeat.digital</span>
              <a
                className="transition-colors hover:text-primary"
                href="https://playbeat.digital/"
                target="_blank"
                rel="noreferrer"
              >
                playbeat.digital
              </a>
            </p>
          </div>
        </footer>
      </div>
    </div>
  );
}

export function PageLoader() {
  return (
    <div className="flex items-center justify-center py-24">
      <div className="h-8 w-8 animate-spin rounded-full border-2 border-primary/30 border-t-primary" />
    </div>
  );
}
