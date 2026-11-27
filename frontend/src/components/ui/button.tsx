import type { ComponentProps } from "react";
import { cn } from "@/lib/utils";

export function buttonStyles(variant: "primary" | "secondary" = "primary") {
  return cn("inline-flex min-h-11 items-center justify-center gap-2 rounded-xl px-5 py-3 text-sm font-medium transition-colors disabled:cursor-not-allowed disabled:opacity-50",
    variant === "primary" ? "bg-primary text-background hover:bg-primary/90" : "border border-border bg-background text-primary hover:bg-surface-strong");
}

export function Button({ className, variant = "primary", type = "button", ...props }: ComponentProps<"button"> & { variant?: "primary" | "secondary" }) {
  return <button type={type} className={cn(buttonStyles(variant), className)} {...props} />;
}
