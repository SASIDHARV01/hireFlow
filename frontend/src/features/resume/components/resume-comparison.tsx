"use client";
import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { sessionRequest } from "@/features/auth/api";
import type { Comparison, Resume, ResumeDetail } from "@/features/resume/schemas";
import { useResumeAuth, resumeRetry } from "@/features/resume/hooks";
import { SystemPanel } from "@/components/ui/system-panel";
import { Button } from "@/components/ui/button";

export function ResumeComparison({ original, resumes, userId }: { original?: ResumeDetail; resumes: Resume[]; userId: string }) {
  const [target, setTarget] = useState("");
  const validTarget = resumes.some(item => item.id === target && item.id !== original?.id) ? target : "";
  const enabled = !!original?.extracted_text && !!validTarget;
  const comparison = useQuery({ queryKey: ["resume-comparison", userId, original?.id, validTarget], queryFn: ({ signal }) => sessionRequest<Comparison>(`/api/resumes/${original!.id}/compare/${validTarget}`, { signal }), enabled, retry: resumeRetry });
  const other = useQuery({ queryKey: ["resume", userId, validTarget], queryFn: ({ signal }) => sessionRequest<ResumeDetail>(`/api/resumes/${validTarget}`, { signal }), enabled, retry: resumeRetry });
  const expired = useResumeAuth(comparison.error, other.error);
  if (expired) return <p role="status">Returning to sign in…</p>;
  return <SystemPanel className="min-w-0 bg-background"><h2 className="text-xl font-medium">Original vs improved</h2><p className="mt-3 text-sm leading-7 text-muted">Use the selected version as your original. Choose another version to review the differences.</p><label htmlFor="comparison-version" className="mt-5 mb-2 block text-sm font-medium">Compare with</label><select id="comparison-version" className="min-h-11 w-full min-w-0 rounded-xl border border-border bg-background p-3 text-sm" value={validTarget} onChange={event => setTarget(event.target.value)} disabled={!original?.extracted_text || resumes.length < 2}><option value="">Choose a different version</option>{resumes.filter(item => item.id !== original?.id).map(item => <option key={item.id} value={item.id}>Version {item.version} · {item.original_filename}</option>)}</select>
    {resumes.length < 2 && <p className="mt-3 text-sm text-muted">Upload or generate another version to compare.</p>}
    {enabled && (comparison.isPending || other.isPending) && <p role="status" className="mt-5">Comparing resume versions…</p>}
    {enabled && (comparison.isError || other.isError) && <div className="mt-5"><p role="alert" className="text-sm text-danger">{comparison.error?.message ?? other.error?.message}</p><Button variant="secondary" className="mt-3" onClick={() => { void comparison.refetch(); void other.refetch(); }}>Retry comparison</Button></div>}
    {enabled && comparison.data && other.data && <div className="mt-6 space-y-5"><h3 className="font-medium">{comparison.data.total_changes} {comparison.data.total_changes === 1 ? "change" : "changes"} reported</h3>{comparison.data.total_changes === 0 && <p className="text-sm text-muted">These versions contain the same non-empty text lines.</p>}<div className="grid min-w-0 gap-4 lg:grid-cols-2"><section className="min-w-0 rounded-xl border border-border p-4"><h3 className="text-sm font-medium">Original · v{original!.version}</h3><pre className="mt-3 max-h-80 overflow-auto whitespace-pre-wrap break-words font-sans text-sm leading-7">{original!.extracted_text}</pre></section><section className="min-w-0 rounded-xl border border-border bg-surface p-4"><h3 className="text-sm font-medium">Compared · v{other.data.version}</h3><pre className="mt-3 max-h-80 overflow-auto whitespace-pre-wrap break-words font-sans text-sm leading-7">{other.data.extracted_text}</pre></section></div><ol className="space-y-3">{comparison.data.changes.map((change, index) => <li key={index} className="rounded-xl border border-border p-4"><p className="mb-3 font-mono text-[10px] uppercase text-primary">{change.type}</p><div className="grid gap-4 lg:grid-cols-2"><p className="whitespace-pre-wrap break-words text-sm leading-7"><span className="mb-1 block text-xs text-muted">Original</span>{change.original || "—"}</p><p className="whitespace-pre-wrap break-words text-sm leading-7"><span className="mb-1 block text-xs text-muted">Compared version</span>{change.improved || "—"}</p></div></li>)}</ol></div>}
  </SystemPanel>;
}
