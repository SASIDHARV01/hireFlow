"use client";
import { useState } from "react";
import Link from "next/link";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { sessionRequest } from "@/features/auth/api";
import { useQueryAuth, queryRetry } from "@/lib/auth/query";
import { jobTextSchema, jobUrlSchema, jobMetadataSchema, jobFileError, type JobDetail, type JobSummary } from "../schemas";
import { SystemPanel } from "@/components/ui/system-panel";
import { TerminalLabel } from "@/components/ui/terminal-label";
import { Button, buttonStyles } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

type Mode = "text" | "pdf" | "image" | "url";
type Fields = { role_title: string; company_name: string; job_description?: string; url?: string };
export function JobWorkspace({ userId }: { userId: string }) {
 const client = useQueryClient(); const [mode, setMode] = useState<Mode>("text"); const [selected, setSelected] = useState("");
 const list = useQuery({ queryKey: ["jobs", userId], queryFn: ({ signal }) => sessionRequest<JobSummary[]>("/api/job-descriptions", { signal }), retry: queryRetry });
 const expired = useQueryAuth(list.error);
 if (expired) return <p role="status">Returning to sign in…</p>;
 return <div className="space-y-6"><div className="flex flex-wrap items-start justify-between gap-4"><div><TerminalLabel>{"// 03 / Job descriptions"}</TerminalLabel><h1 className="mt-3 text-3xl font-semibold">Define your next opportunity.</h1><p className="mt-3 text-sm leading-7 text-muted">Save a role, then compare its requirements with your experience.</p></div><Button variant="secondary" disabled={list.isFetching} onClick={() => list.refetch()}>Refresh history</Button></div>
 <SystemPanel><h2 className="text-xl font-medium">Add a job description</h2><div role="group" aria-label="Job description source" className="my-5 flex flex-wrap gap-2">{(["text", "pdf", "image", "url"] as Mode[]).map(value => <Button key={value} variant={mode === value ? "primary" : "secondary"} aria-pressed={mode === value} onClick={() => setMode(value)}>{({ text: "Paste text", pdf: "PDF", image: "Image", url: "Web URL" })[value]}</Button>)}</div><JobForm key={mode} mode={mode} onSaved={job => { setSelected(job.id); client.setQueryData(["job", userId, job.id], job); void client.invalidateQueries({ queryKey: ["jobs", userId] }); void client.invalidateQueries({ queryKey: ["resume-jobs", userId] }); }} /></SystemPanel>
 <div className="grid min-w-0 gap-6 xl:grid-cols-[320px_minmax(0,1fr)]"><SystemPanel><h2 className="text-xl font-medium">Job history</h2>{list.isPending && <p role="status" className="mt-4">Loading job descriptions…</p>}{list.isError && <p role="alert" className="mt-4 text-sm text-danger">{list.error.message} Use Refresh history to retry.{list.data ? " Showing previously loaded jobs." : ""}</p>}{list.data?.length === 0 && <p className="mt-4 text-sm text-muted">No job descriptions yet. Add your first role above.</p>}<ul className="mt-4 space-y-3">{list.data?.map(job => <li key={job.id}><button type="button" aria-pressed={selected === job.id} onClick={() => setSelected(job.id)} className="w-full rounded-xl border border-border bg-background p-4 text-left aria-pressed:border-primary"><span className="block break-words font-medium">{job.role_title || "Untitled role"}</span><span className="mt-2 block break-words text-sm text-muted">{job.company_name || "Company not specified"}</span><span className="mt-2 block font-mono text-xs text-muted">{job.source_type.toUpperCase()} · {new Date(job.created_at).toLocaleDateString("en", { timeZone: "UTC" })}</span></button></li>)}</ul></SystemPanel>{selected ? <JobPreview key={selected} id={selected} userId={userId} /> : <SystemPanel><h2 className="text-xl font-medium">Saved description</h2><p className="mt-4 text-sm text-muted">Select a job to review the extracted text before analysis.</p></SystemPanel>}</div></div>;
}
function JobForm({ mode, onSaved }: { mode: Mode; onSaved: (job: JobDetail) => void }) {
 const [file, setFile] = useState<File | null>(null); const [fileKey, setFileKey] = useState(0); const [fileMessage, setFileMessage] = useState("");
 const form = useForm<Fields>({ resolver: zodResolver(mode === "text" ? jobTextSchema : mode === "url" ? jobUrlSchema : jobMetadataSchema), defaultValues: { role_title: "", company_name: "", job_description: "", url: "" } });
 const save = useMutation({ mutationFn: async (values: Fields) => {
  let body: BodyInit = JSON.stringify(values);
  if (mode === "pdf" || mode === "image") { const data = new FormData(); data.set("file", file!); data.set("role_title", values.role_title); data.set("company_name", values.company_name); body = data; }
  return sessionRequest<JobDetail>(`/api/job-descriptions/${mode}`, { method: "POST", body });
 }, onSuccess: onSaved });
 const expired = useQueryAuth(save.error);
 if (expired) return <p role="status">Returning to sign in…</p>;
 return <form className="space-y-4" onSubmit={form.handleSubmit(values => { if (mode === "pdf" || mode === "image") { const error = file ? jobFileError(file, mode) : "Choose a file."; setFileMessage(error || ""); if (error) return; } save.mutate(values); })}>
 <div className="grid gap-4 sm:grid-cols-2">{(["role_title", "company_name"] as const).map(name => <div key={name}><label htmlFor={name} className="mb-2 block text-sm">{name === "role_title" ? "Role title" : "Company name"} (optional)</label><Input id={name} maxLength={150} disabled={save.isPending} {...form.register(name)} aria-describedby={`${name}-error`} /><p id={`${name}-error`} className="text-sm text-danger">{form.formState.errors[name]?.message}</p></div>)}</div>
 {mode === "text" && <div><label htmlFor="job-text" className="mb-2 block text-sm">Job description text</label><textarea id="job-text" rows={8} maxLength={30000} disabled={save.isPending} {...form.register("job_description")} aria-describedby="source-error" className="w-full rounded-xl border border-border bg-background p-4 text-sm leading-7" /><p className="text-xs text-muted">50–30,000 characters. Include responsibilities and required skills.</p></div>}
 {mode === "url" && <div><label htmlFor="job-url" className="mb-2 block text-sm">Public job page URL</label><Input id="job-url" type="url" disabled={save.isPending} {...form.register("url")} aria-describedby="source-error" placeholder="https://company.example/careers/role" /><p className="mt-2 text-sm text-muted">Use a public page with readable text. Pages requiring sign-in may not work; paste the description instead.</p></div>}
 {(mode === "pdf" || mode === "image") && <div><label htmlFor="job-file" className="mb-2 block text-sm">{mode === "pdf" ? "Job description PDF" : "Job description image"}</label><Input key={fileKey} id="job-file" type="file" accept={mode === "pdf" ? ".pdf,application/pdf" : ".png,.jpg,.jpeg,.webp,image/png,image/jpeg,image/webp"} disabled={save.isPending} onChange={event => { setFile(event.target.files?.[0] || null); setFileMessage(""); save.reset(); }} aria-describedby="source-error" /><p className="mt-2 text-sm text-muted">Up to 5 MB. {mode === "pdf" ? "Use a PDF with selectable text." : "Use a clear image with legible text. Review the extracted text for OCR errors."}</p></div>}
 <p id="source-error" role="alert" className="text-sm text-danger">{fileMessage || form.formState.errors.job_description?.message || form.formState.errors.url?.message}</p>
 {save.isError && <p role="alert" className="text-sm text-danger">{save.error.message} Refresh history before trying again in case the job was saved.</p>}{save.isSuccess && <p role="status" className="text-sm text-primary">Job description saved. Review it below or start an analysis.</p>}<Button type="submit" disabled={save.isPending || save.isSuccess}>{save.isPending ? "Reading and saving…" : save.isSuccess ? "Saved" : "Save job description"}</Button>{save.isSuccess && <Button variant="secondary" onClick={() => { save.reset(); form.reset(); setFile(null); setFileKey(value => value + 1); }}>Add another</Button>}</form>;
}
function JobPreview({ id, userId }: { id: string; userId: string }) {
 const detail = useQuery({ queryKey: ["job", userId, id], queryFn: ({ signal }) => sessionRequest<JobDetail>(`/api/job-descriptions/${id}`, { signal }), retry: queryRetry });
 const expired = useQueryAuth(detail.error); if (expired) return <p role="status">Returning to sign in…</p>;
 return <SystemPanel className="min-w-0">{detail.isPending ? <p role="status">Loading job description…</p> : detail.isError ? <><p role="alert">{detail.error.message}</p><Button onClick={() => detail.refetch()} variant="secondary" className="mt-3">Retry description</Button></> : <><TerminalLabel>{detail.data.source_type} source</TerminalLabel><h2 className="mt-3 break-words text-xl font-medium">{detail.data.role_title || "Untitled role"}</h2><p className="mt-2 text-sm text-muted">{detail.data.company_name}</p>{detail.data.source_url && <p className="mt-3 break-all text-xs text-muted">Source: {detail.data.source_url}</p>}<pre className="my-5 max-h-[32rem] overflow-auto whitespace-pre-wrap break-words font-sans text-sm leading-7">{detail.data.normalized_text || detail.data.raw_text || "No extracted text available."}</pre><Link className={buttonStyles()} href={`/analyses?job=${id}`}>Analyze against a resume</Link></>}</SystemPanel>;
}
