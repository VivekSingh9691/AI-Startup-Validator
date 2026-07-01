"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  Rocket,
  FileText,
  Settings,
  LogOut,
  Sparkles,
  PlusCircle,
  type LucideIcon,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { useAuth } from "@/contexts/auth-context";
import { Button } from "@/components/ui/button";
import { navItems, type NavIcon } from "@/components/layout/nav-items";

const iconMap: Record<NavIcon, LucideIcon> = {
  LayoutDashboard,
  Rocket,
  PlusCircle,
  FileText,
  Settings,
};

export function Sidebar() {
  const pathname = usePathname();
  const { logout } = useAuth();

  return (
    <aside className="hidden lg:flex w-64 flex-col border-r bg-card/50 backdrop-blur-sm" aria-label="Sidebar">
      <div className="flex h-16 items-center gap-2 border-b px-6">
        <Sparkles className="h-6 w-6 text-primary" aria-hidden />
        <span className="font-bold text-lg">Startup Validator</span>
      </div>
      <nav className="flex-1 space-y-1 p-4" aria-label="Main">
        {navItems.map((item) => {
          const Icon = iconMap[item.icon];
          const active = pathname === item.href || pathname.startsWith(item.href + "/");
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                active
                  ? "bg-primary text-primary-foreground"
                  : "text-muted-foreground hover:bg-accent hover:text-accent-foreground"
              )}
            >
              <Icon className="h-4 w-4" aria-hidden />
              {item.label}
            </Link>
          );
        })}
      </nav>
      <div className="border-t p-4">
        <Button variant="ghost" className="w-full justify-start gap-3" onClick={() => logout()}>
          <LogOut className="h-4 w-4" aria-hidden />
          Logout
        </Button>
      </div>
    </aside>
  );
}
