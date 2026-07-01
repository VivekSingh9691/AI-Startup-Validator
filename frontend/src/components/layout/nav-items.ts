export const navItems = [
  { href: "/dashboard", label: "Dashboard", icon: "LayoutDashboard" },
  { href: "/startups", label: "Startups", icon: "Rocket" },
  { href: "/startups/new", label: "New Startup", icon: "PlusCircle" },
  { href: "/reports", label: "Reports", icon: "FileText" },
  { href: "/settings", label: "Settings", icon: "Settings" },
] as const;

export type NavIcon =
  | "LayoutDashboard"
  | "Rocket"
  | "PlusCircle"
  | "FileText"
  | "Settings";
