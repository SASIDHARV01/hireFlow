"use client";
import { usePathname } from "next/navigation";
import { TerminalLabel } from "@/components/ui/terminal-label";
import { ThemeToggle } from "@/components/ui/theme-toggle";
import { LogoutButton } from "@/features/auth/components/logout-button";

export function AppHeader({ name }: { name: string }) {
  const pathname = usePathname();
  return <header className="flex flex-wrap items-center justify-between gap-3 border-b border-border bg-background/90 px-5 py-5 md:px-10"><TerminalLabel>Workspace / {pathname.startsWith("/resumes") ? "Resumes" : pathname.startsWith("/job-descriptions") ? "Job descriptions" : pathname.startsWith("/analyses") ? "Analyses" : pathname.startsWith("/roadmap") ? "Roadmap" : pathname.startsWith("/coach") ? "AI career coach" : "Overview"}</TerminalLabel><div className="flex flex-wrap items-center gap-3"><ThemeToggle /><span className="max-w-48 truncate text-sm" title={name}>{name}</span><LogoutButton /></div></header>;
}
