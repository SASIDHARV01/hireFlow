import type { ComponentProps } from "react";
import { cn } from "@/lib/utils";

// Pair with a visible label and aria-describedby for help or validation text.
export function Input({ className, ...props }: ComponentProps<"input">) {
  return <input className={cn("min-h-11 w-full rounded-xl border border-border bg-background px-4 py-3 text-sm placeholder:text-muted disabled:opacity-50 aria-invalid:border-danger", className)} {...props} />;
}
