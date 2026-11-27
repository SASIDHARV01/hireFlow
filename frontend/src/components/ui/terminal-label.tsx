import type { ComponentProps } from "react";
import { cn } from "@/lib/utils";

export function TerminalLabel({ className, ...props }: ComponentProps<"span">) {
  return <span className={cn("font-mono text-[11px] uppercase tracking-[0.12em] text-muted", className)} {...props} />;
}
