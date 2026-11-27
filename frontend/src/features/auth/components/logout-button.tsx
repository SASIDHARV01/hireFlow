"use client";
import { useState } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { sessionRequest } from "@/features/auth/api";
import { Button } from "@/components/ui/button";

export function LogoutButton() {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const client = useQueryClient();
  return <div><Button variant="secondary" disabled={busy} onClick={async () => {
    setBusy(true); setError("");
    try { await sessionRequest("/api/auth/logout", { method: "POST" }); client.clear(); window.location.replace("/login"); }
    catch { setError("Could not sign out. Please retry."); setBusy(false); }
  }}>{busy ? "Signing out…" : "Sign out"}</Button>{error && <p role="alert" className="mt-2 text-sm text-danger">{error}</p>}</div>;
}
