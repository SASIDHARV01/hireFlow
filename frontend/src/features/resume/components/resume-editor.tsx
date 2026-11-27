"use client";
import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { sessionRequest } from "@/features/auth/api";
import { generationSchema, type Resume, type ResumeDetail, type JobSummary, type Improvement } from "@/features/resume/schemas";
import { useResumeAuth, resumeRetry } from "@/features/resume/hooks";
import { ResumeComparison } from "@/features/resume/components/resume-comparison";
import { SystemPanel } from "@/components/ui/system-panel";
import { Button } from "@/components/ui/button";

export function ResumeEditor({ resume, resumes, userId, onSelect, onNotice }: { resume: Resume; resumes: Resume[]; userId: string; onSelect: (id: string | null) => void; onNotice: (text: string) => void }) {
  const client = useQueryClient();
  const [confirmDelete, setConfirmDelete] = useState(false);
  const [report, setReport] = useState<Improvement | null>(null);
  const form = useForm<{ job_description_id: string }>({ resolver: zodResolver(generationSchema), defaultValues: { job_description_id: "" } });
  const detail = useQuery({ queryKey: ["resume", userId, resume.id], queryFn: ({ signal }) => sessionRequest<ResumeDetail>(`/api/resumes/${resume.id}`, { signal }), retry: resumeRetry });
  const jobs = useQuery({ queryKey: ["resume-jobs", userId], queryFn: ({ signal }) => sessionRequest<JobSummary[]>("/api/resumes/job-descriptions", { signal }), retry: resumeRetry });
  async function invalidate() {
    await Promise.all([client.invalidateQueries({ queryKey: ["resumes", userId] }), client.invalidateQueries({ queryKey: ["dashboard", userId] })]);
  }
  const action = useMutation({
    mutationFn: async ({ kind, jobId }: { kind: "active" | "delete" | "improve" | "generate-improved-version"; jobId?: string }) => {
      const path = `/api/resumes/${resume.id}${kind === "delete" ? "" : `/${kind}`}`;
      const result = await sessionRequest<Resume | Improvement>(path, { method: kind === "delete" ? "DELETE" : kind === "active" ? "PATCH" : "POST", ...(jobId ? { body: JSON.stringify({ job_description_id: jobId }) } : {}) });
      return { kind, result };
    },
    onSuccess: async ({ kind, result }) => {
      if (kind === "improve") { setReport(result as Improvement); return; }
      if (kind === "delete") {
        onSelect(null); onNotice(`Deleted version ${resume.version}.`);
        client.removeQueries({ queryKey: ["resume", userId, resume.id] });
        client.removeQueries({ queryKey: ["resume-comparison", userId] });
      } else if (kind === "generate-improved-version") {
        const generated = result as Resume;
        onNotice(`Created version ${generated.version}. Compare it with version ${resume.version} below before setting it active.`);
      } else onNotice(`Version ${resume.version} is now active.`);
      await invalidate();
    },
    onError: () => { void invalidate(); },
  });
  const expired = useResumeAuth(detail.error, jobs.error, action.error);
  if (expired) return <p role="status">Returning to sign in…</p>;
  const busy = action.isPending;
  const hasText = !!detail.data?.extracted_text;
  return <div className="min-w-0 space-y-6">
    <SystemPanel className="bg-background"><div className="flex flex-wrap justify-between gap-3"><div><h2 className="text-xl font-medium">Version {resume.version}</h2><p className="mt-2 break-all text-sm text-muted">{resume.original_filename}</p></div><div className="flex flex-wrap gap-2"><Button variant="secondary" disabled={busy || resume.is_active} onClick={() => action.mutate({ kind: "active" })}>{resume.is_active ? "Active resume" : "Set active"}</Button><Button variant="secondary" disabled={busy} onClick={() => setConfirmDelete(!confirmDelete)}>Delete</Button></div></div>
      {confirmDelete && <div role="group" aria-label="Confirm resume deletion" className="mt-5 rounded-xl border border-danger p-4"><h3 className="font-medium">Delete version {resume.version}?</h3><p className="mt-2 text-sm leading-6">This permanently removes the resume and linked analyses and roadmaps. {resume.is_active ? "A remaining resume becomes active, if one exists." : ""}</p><div className="mt-4 flex flex-wrap gap-2"><Button disabled={busy} onClick={() => action.mutate({ kind: "delete" })}>Confirm deletion</Button><Button variant="secondary" disabled={busy} onClick={() => setConfirmDelete(false)}>Cancel</Button></div></div>}
      {action.isError && <p role="alert" className="mt-4 text-sm text-danger">{action.error.message} Refresh the history before retrying a save or deletion.</p>}
      {busy && <p role="status" className="mt-4 text-sm text-muted">{action.variables.kind === "generate-improved-version" ? "Creating a new version…" : "Updating your resume workspace…"}</p>}
      {detail.isPending ? <p role="status" className="mt-5">Loading resume text…</p> : detail.isError ? <div className="mt-5"><p role="alert">{detail.error.message}</p><Button variant="secondary" onClick={() => detail.refetch()}>Retry resume text</Button></div> : <details className="mt-5 rounded-xl border border-border p-4"><summary className="cursor-pointer text-sm font-medium">Extracted resume text</summary><pre className="mt-4 max-h-96 overflow-auto whitespace-pre-wrap break-words font-sans text-sm leading-7">{detail.data.extracted_text || "No readable text is available for this version."}</pre></details>}
    </SystemPanel>
    <SystemPanel><h2 className="text-xl font-medium">Review and improve</h2><p className="mt-3 text-sm leading-7 text-muted">Choose a saved job description to review bullet and keyword suggestions. Generate a new text version, then compare the changes. Your original document stays unchanged.</p>
      {jobs.isPending ? <p role="status" className="mt-4">Loading saved job descriptions…</p> : jobs.isError ? <div className="mt-4"><p role="alert">{jobs.error.message}</p><Button variant="secondary" onClick={() => jobs.refetch()}>Retry job descriptions</Button></div> : !jobs.data.length ? <p className="mt-5 rounded-xl border border-dashed border-border p-4 text-sm">No saved job descriptions yet. Add a role in Job descriptions, then return here for improvement suggestions.</p> : <form className="mt-5 space-y-3" onSubmit={form.handleSubmit(values => action.mutate({ kind: "improve", jobId: values.job_description_id }))}>
        <label htmlFor="resume-job" className="block text-sm font-medium">Target job description</label><select id="resume-job" className="min-h-11 w-full min-w-0 rounded-xl border border-border bg-background p-3 text-sm" {...form.register("job_description_id", { onChange: () => { setReport(null); action.reset(); } })} disabled={busy} aria-describedby="resume-job-error"> <option value="">Choose a saved role</option>{jobs.data.map(job => <option key={job.id} value={job.id}>{job.role_title || "Untitled role"}{job.company_name ? ` · ${job.company_name}` : ""}</option>)}</select><p id="resume-job-error" className="text-sm text-danger">{form.formState.errors.job_description_id?.message}</p><div className="flex flex-wrap gap-2"><Button type="submit" disabled={busy || !hasText}>Review suggestions</Button><Button variant="secondary" disabled={busy || !hasText} onClick={form.handleSubmit(values => action.mutate({ kind: "generate-improved-version", jobId: values.job_description_id }))}>Generate improved version</Button></div>
      </form>}
      {!detail.isPending && !hasText && <p className="mt-3 text-sm text-muted">Readable resume text is required for improvement and comparison.</p>}
      <p className="mt-4 text-xs leading-6 text-muted">Generated versions contain text, not the original PDF/DOCX layout. Review suggestions for accuracy; keyword suggestions are not automatically added to your experience.</p>
      {report && <div className="mt-6 space-y-4"><h3 className="font-medium">{report.weak_bullet_count} of {report.total_bullets} bullets could be stronger</h3>{report.bullets.length === 0 && <p className="text-sm text-muted">No experience or project bullets were identified.</p>}{report.bullets.map((bullet, index) => <div key={index} className="rounded-xl border border-border bg-background p-4"><p className="break-words text-sm font-medium">{bullet.bullet}</p><ul className="mt-2 list-inside list-disc text-xs leading-6 text-muted">{bullet.issues.map(issue => <li key={issue}>{issue}</li>)}</ul>{bullet.suggested_rewrite && <p className="mt-3 break-words text-sm leading-7"><strong>Suggested:</strong> {bullet.suggested_rewrite}</p>}{!bullet.needs_improvement && <p className="mt-2 text-xs text-primary">No issues flagged</p>}</div>)}<h3 className="font-medium">Keyword suggestions</h3>{report.keyword_suggestions.length ? <ul className="space-y-2">{report.keyword_suggestions.map(item => <li key={item.skill} className="text-sm leading-7"><strong>{item.skill}:</strong> {item.suggestion}</li>)}</ul> : <p className="text-sm text-muted">No missing keywords were reported for this job description.</p>}</div>}
    </SystemPanel>
    <ResumeComparison original={detail.data} resumes={resumes} userId={userId} />
  </div>;
}
