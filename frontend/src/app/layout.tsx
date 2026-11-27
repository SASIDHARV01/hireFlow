import type { Metadata } from "next";
import Script from "next/script";

import { themeInitializerScript } from "@/lib/theme";
import { QueryProvider } from "@/providers/query-provider";
import { ThemeProvider } from "@/providers/theme-provider";

import "./globals.css";

export const metadata: Metadata = {
  title: "HireFlow",
  description:
    "AI-powered personalized career intelligence.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body>
        <Script id="hireflow-theme" strategy="beforeInteractive">
          {themeInitializerScript}
        </Script>
        <a href="#main-content" className="skip-link">Skip to content</a>
        <ThemeProvider>
          <QueryProvider>
            {children}
          </QueryProvider>
        </ThemeProvider>
      </body>
    </html>
  );
}
