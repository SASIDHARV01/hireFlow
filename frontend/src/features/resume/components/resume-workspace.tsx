"use client";
import { useRef, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { FileUp, RefreshCw } from "lucide-react";
import { sessionRequest } from "@/features/auth/api";
import { uploadError, type Resume } from "@/features/resume/schemas";
import { useResumeAuth, resumeRetry } from "@/features/resume/hooks";
import { ResumeEditor } from "@/features/resume/components/resume-editor";
import { SystemPanel } from "@/components/ui/system-panel";
import { Button } from "@/components/ui/button";
import { TerminalLabel } from "@/components/ui/terminal-label";

export function ResumeWorkspace({ userId }: { userId: string }) {
  const client = useQueryClient();
  const input = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [validation, setValidation] = useState("");
  const [selected, setSelected] = useState<string | null>(null);
  const [notice, setNotice] = useState("");
  const list = useQuery({ queryKey: ["resumes", userId], queryFn: ({ signal }) => sessionRequest<Resume[]>("/api/resumes", { signal }), retry: resumeRetry });
  const upload = useMutation({
    mutationFn: async (file: File) => { const data = new FormData(); data.set("file", file); return sessionRequest<Resume>("/api/resumes", { method: "POST", body: data }); },
    onSuccess: async (resume) => {
      setSelected(resume.id); setFile(null); if (input.current) input.current.value = "";
      setNotice(`Uploaded ${resume.original_filename} as version ${resume.version}.`);
      await Promise.all([client.invalidateQueries({ queryKey: ["resumes", userId] }), client.invalidateQueries({ queryKey: ["dashboard", userId] })]);
    },
    onError: () => { void client.invalidateQueries({ queryKey: ["resumes", userId] }); },
  });
  const expired = useResumeAuth(list.error, upload.error);
  if (expired) return <p role="status">Returning to sign in…</p>;
  const resumes = list.data ?? [];
  const active = resumes.find(item => item.is_active);
  const current = resumes.find(item => item.id === selected) ?? active ?? resumes[0];
  return <div className="space-y-6">
    <div className="flex flex-wrap items-start justify-between gap-4"><div><TerminalLabel>{"// 02 / Resume workspace"}</TerminalLabel><h1 className="mt-3 text-3xl font-semibold tracking-tight">Your experience, in focus.</h1><p className="mt-3 text-sm leading-7 text-muted">Keep your versions together. Review changes before making your next move.</p></div><Button variant="secondary" disabled={list.isFetching} onClick={() => list.refetch()}><RefreshCw size={15} aria-hidden="true" />{list.isFetching ? "Refreshing…" : "Refresh resumes"}</Button></div>
    <SystemPanel className="bg-background"><div className="flex items-center gap-3"><FileUp size={22} aria-hidden="true" className="text-primary" /><h2 className="text-xl font-medium">Upload a resume</h2></div><p id="upload-help" className="mt-3 text-sm text-muted">PDF or DOCX, up to 5 MB. Use a document with selectable text.</p>
      <form className="mt-5 flex flex-wrap items-end gap-4" onSubmit={event => { event.preventDefault(); setNotice(""); if (!file) { setValidation("Choose a resume first."); return; } const error = uploadError(file); if (error) { setValidation(error); return; } setValidation(""); upload.mutate(file); }}>
        <div className="min-w-0 flex-1"><label htmlFor="resume-file" className="mb-2 block text-sm font-medium">Resume file</label><input ref={input} id="resume-file" type="file" accept=".pdf,.docx" disabled={upload.isPending} aria-describedby="upload-help upload-error" className="w-full min-w-0 rounded-xl border border-border p-3 text-sm file:mr-3 file:rounded-lg file:border-0 file:bg-surface-strong file:px-3 file:py-2" onChange={event => { const next = event.target.files?.[0] ?? null; setFile(next); setValidation(next ? uploadError(next) ?? "" : ""); upload.reset(); }} /></div>
        <Button type="submit" disabled={upload.isPending}>{upload.isPending ? "Uploading and extracting…" : "Upload resume"}</Button>
      </form><p id="upload-error" role={validation || upload.error ? "alert" : undefined} className="mt-3 text-sm text-danger">{validation || upload.error?.message}</p>{upload.isError && <p className="mt-2 text-xs text-muted">If the request timed out, refresh the list before uploading again.</p>}
    </SystemPanel>
    {notice && <p role="status" className="rounded-xl bg-surface-strong p-4 text-sm">{notice}</p>}
    <SystemPanel><TerminalLabel>Active resume</TerminalLabel><p className="mt-2 break-words text-lg font-medium">{active ? `${active.original_filename} · v${active.version}` : list.isPending ? "Loading…" : list.isError ? "Active resume unavailable" : "No active resume selected"}</p><p className="mt-2 text-sm text-muted">{active ? "This is the resume selected for your workspace." : "Upload a resume, then use Set active on the version you want to use."}</p></SystemPanel>
    {list.isPending ? <p role="status">Loading your resume history…</p> : list.isError && !list.data ? <SystemPanel><p role="alert">{list.error.message}</p><Button className="mt-4" onClick={() => list.refetch()}>Retry resume history</Button></SystemPanel> : <>
      {list.isError && <p role="alert" className="text-sm text-danger">Refresh failed. Showing your last loaded resume history.</p>}
      {!resumes.length ? <SystemPanel className="border-dashed bg-background"><h2 className="text-xl font-medium">A clean page to start.</h2><p className="mt-3 text-sm text-muted">Upload your first resume to begin building your version history.</p></SystemPanel> : <div className="grid items-start gap-6 xl:grid-cols-[280px_minmax(0,1fr)]"><SystemPanel className="min-w-0 bg-background"><h2 className="text-lg font-medium">Version history</h2><p className="mt-2 text-xs leading-6 text-muted">Versions are numbered across your workspace. Choose any two to compare.</p><ul className="mt-4 space-y-2">{resumes.map(resume => <li key={resume.id}><button aria-pressed={current?.id === resume.id} className="w-full rounded-xl border border-border p-3 text-left transition-colors hover:bg-surface aria-pressed:bg-surface-strong" onClick={() => { setSelected(resume.id); setNotice(""); }}><span className="flex justify-between gap-2 text-sm font-medium"><span>Version {resume.version}</span>{resume.is_active && <span className="text-primary">Active</span>}</span><span className="mt-2 block break-all text-xs text-muted">{resume.original_filename}</span><span className="mt-1 block text-xs text-muted">{new Date(resume.created_at).toLocaleDateString("en", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" })}</span><span className="mt-1 block text-xs text-muted">{resume.content_type === "text/plain" ? "Generated text" : "Uploaded document"} · {Math.max(1, Math.round(resume.file_size_bytes / 1024))} KB</span></button></li>)}</ul></SystemPanel>{current && <ResumeEditor key={current.id} resume={current} resumes={resumes} userId={userId} onSelect={setSelected} onNotice={setNotice} />}</div>}
    </>}
  </div>;
}
