"use client";

import { createContext, useCallback, useContext, useEffect, useMemo } from "react";
import { isTheme, nextTheme, THEME_STORAGE_KEY, type Theme } from "@/lib/theme";

type ThemeContextValue = {
  toggleTheme: () => void;
};

const ThemeContext = createContext<ThemeContextValue | null>(null);

export function ThemeProvider({ children }: { children: React.ReactNode }) {
  const applyTheme = useCallback((value: Theme, persist = true) => {
    document.documentElement.dataset.theme = value;
    document.documentElement.style.colorScheme = value;
    if (persist) window.localStorage.setItem(THEME_STORAGE_KEY, value);
  }, []);

  useEffect(() => {
    const syncTheme = (event: StorageEvent) => {
      if (event.key !== THEME_STORAGE_KEY) return;
      const fallback = window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
      applyTheme(isTheme(event.newValue) ? event.newValue : fallback, false);
    };

    window.addEventListener("storage", syncTheme);
    return () => window.removeEventListener("storage", syncTheme);
  }, [applyTheme]);

  const toggleTheme = useCallback(() => {
    const currentTheme = document.documentElement.dataset.theme;
    applyTheme(nextTheme(isTheme(currentTheme) ? currentTheme : "light"));
  }, [applyTheme]);

  const value = useMemo(() => ({ toggleTheme }), [toggleTheme]);
  return <ThemeContext.Provider value={value}>{children}</ThemeContext.Provider>;
}

export function useTheme() {
  const context = useContext(ThemeContext);
  if (!context) throw new Error("useTheme must be used inside ThemeProvider");
  return context;
}
