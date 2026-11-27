"use client";
import { useEffect } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { sessionRequest } from "@/features/auth/api";
import { ApiError } from "@/lib/api/client";
import type { Session } from "@/features/auth/schemas";

export function SessionGuard({ initialSession, children }: { initialSession: Session; children: React.ReactNode }) {
  const client = useQueryClient();
  const query = useQuery({
    queryKey: ["session", initialSession.user.id],
    queryFn: ({ signal }) => sessionRequest<Session>("/api/session", { signal }),
    initialData: initialSession, staleTime: 0, refetchInterval: 60_000, retry: false,
  });
  const expired = query.error instanceof ApiError && query.error.status === 401;
  const accountChanged = query.data?.user.id !== initialSession.user.id;
  useEffect(() => {
    if (accountChanged) { client.clear(); window.location.reload(); return; }
    if (expired) { client.clear(); window.location.replace("/login?reason=session"); }
  }, [expired, accountChanged, client]);
  if (accountChanged) return <p role="status">Updating your workspace…</p>;
  if (expired) return <p role="status">Your session has ended. Returning to sign in…</p>;
  return <>{query.isError && <p role="alert" className="border-b border-border bg-surface p-4 text-sm">We could not refresh your session. <button className="underline" onClick={() => query.refetch()}>Try again</button></p>}{children}</>;
}
