"use client";

import { Moon, Sun } from "lucide-react";
import { useTheme } from "@/providers/theme-provider";

export function ThemeToggle({ showLabel = false }: { showLabel?: boolean }) {
  const { toggleTheme } = useTheme();

  return (
    <button
      type="button"
      onClick={toggleTheme}
      aria-label="Toggle color theme"
      title="Toggle color theme"
      className="inline-flex min-h-11 min-w-11 items-center justify-center gap-2 rounded-xl border border-border bg-surface px-3 text-primary transition-colors hover:border-primary/45 hover:bg-highlight"
    >
      <Sun size={17} aria-hidden="true" className="theme-icon-sun" />
      <Moon size={17} aria-hidden="true" className="theme-icon-moon" />
      {showLabel && <span className="hidden text-sm font-medium xl:inline">Theme</span>}
    </button>
  );
}
