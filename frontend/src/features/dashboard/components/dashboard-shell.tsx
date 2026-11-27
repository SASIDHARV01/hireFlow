"use client";

import { useEffect } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { RefreshCw } from "lucide-react";
import { sessionRequest } from "@/features/auth/api";
import { ApiError } from "@/lib/api/client";
import type { DashboardSummary } from "@/features/dashboard/schemas";
import { DashboardOverview } from "@/features/dashboard/components/dashboard-overview";
import { DashboardLoading } from "@/features/dashboard/components/dashboard-loading";
import { Button } from "@/components/ui/button";
import { SystemPanel } from "@/components/ui/system-panel";
import { TerminalLabel } from "@/components/ui/terminal-label";

export function DashboardShell({ userId }: { userId: string }) {
  const client = useQueryClient();
  const query = useQuery({
    queryKey: ["dashboard", userId],
    queryFn: ({ signal }) => sessionRequest<DashboardSummary>("/api/dashboard", { signal }),
    staleTime: 30_000,
    retry: (count, error) => count < 1 && !(error instanceof ApiError && error.status < 500),
  });
  const expired = query.error instanceof ApiError && query.error.status === 401;
  useEffect(() => {
    if (expired) { client.clear(); window.location.replace("/login?reason=session"); }
  }, [expired, client]);

  if (expired) return <p role="status">Your session has ended. Returning to sign in…</p>;
  if (query.isPending) return <DashboardLoading />;
  if (!query.data) return <SystemPanel>
    <h1 className="text-2xl font-semibold">Your overview couldn’t load.</h1>
    <p role="alert" className="mt-3 text-sm text-muted">{query.error?.message ?? "Please try again in a moment."}</p>
    <Button className="mt-5" onClick={() => query.refetch()} disabled={query.isFetching}>{query.isFetching ? "Retrying…" : "Try again"}</Button>
  </SystemPanel>;

  return <div className="space-y-6">
    <div className="flex flex-wrap items-center justify-between gap-3">
      <TerminalLabel>{"// 01 / Career overview"}</TerminalLabel>
      <Button variant="secondary" onClick={() => query.refetch()} disabled={query.isFetching}>
        <RefreshCw size={15} aria-hidden="true" className={query.isFetching ? "animate-spin" : ""} />
        {query.isFetching ? "Refreshing…" : "Refresh overview"}
      </Button>
    </div>
    {query.isError && <p role="alert" className="rounded-xl border border-border bg-surface p-4 text-sm">Refresh failed. Showing your last loaded overview. Try refreshing again.</p>}
    <DashboardOverview data={query.data} />
  </div>;
}
