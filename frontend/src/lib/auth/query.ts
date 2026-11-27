"use client";
import { useEffect } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { ApiError } from "@/lib/api/client";

export function useQueryAuth(...errors: unknown[]) {
  const client = useQueryClient();
  const expired = errors.some(error => error instanceof ApiError && error.status === 401);
  useEffect(() => {
    if (expired) { client.clear(); window.location.replace("/login?reason=session"); }
  }, [expired, client]);
  return expired;
}
export const queryRetry = (count: number, error: Error) => count < 1 && !(error instanceof ApiError && error.status < 500);
