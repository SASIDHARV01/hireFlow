import { FileText, ScanLine, Route, Target, CircleCheck, Clock3 } from "lucide-react";
import { SystemPanel } from "@/components/ui/system-panel";
import { TerminalLabel } from "@/components/ui/terminal-label";
import type { DashboardSummary } from "@/features/dashboard/schemas";
import { formatDate, formatScore, profileLabel } from "@/features/dashboard/format";

function Progress({ value, label }: { value: number; label: string }) {
  return <div role="progressbar" aria-label={label} aria-valuemin={0} aria-valuemax={100} aria-valuenow={value} className="h-2 overflow-hidden rounded-full bg-border/50">
    <div className="h-full rounded-full bg-primary" style={{ width: `${value}%` }} />
  </div>;
}

function Empty({ children }: { children: React.ReactNode }) {
  return <p className="mt-5 rounded-xl border border-dashed border-border p-5 text-sm leading-7 text-muted">{children}</p>;
}

export function DashboardOverview({ data }: { data: DashboardSummary }) {
  const metrics = [
    { label: "Resumes", value: data.resume_count.toLocaleString("en"), icon: FileText, note: "Saved in your workspace" },
    { label: "Analyses", value: data.analysis_count.toLocaleString("en"), icon: ScanLine, note: "Across your job matches" },
    { label: "Roadmaps", value: data.roadmap_count.toLocaleString("en"), icon: Route, note: "Personal learning plans" },
    { label: "Latest match", value: data.latest_analysis ? formatScore(data.latest_analysis.match_score) : "—", icon: Target,
      note: !data.latest_analysis ? "No analysis yet" : data.latest_analysis.match_score === null ? "Score not available yet" : formatDate(data.latest_analysis.created_at) },
  ];
  return <div className="space-y-6">
    <div><h1 className="break-words text-3xl font-semibold tracking-tight sm:text-4xl">Your next chapter, {data.full_name.split(" ")[0] || "welcome"}.</h1><p className="mt-3 text-sm leading-7 text-muted">A clear view of where you are, and what to work on next.</p></div>
    <SystemPanel className="grid gap-7 bg-primary text-background md:grid-cols-[1.5fr_1fr]">
      <div className="min-w-0"><span className="font-mono text-[10px] uppercase tracking-widest text-highlight">Your direction</span><h2 className="mt-3 break-words text-2xl font-medium">{data.career_goal || "Your career goal is still taking shape."}</h2><div className="mt-4 flex flex-wrap gap-x-5 gap-y-2 text-sm text-highlight"><span>{data.interested_field || "Field not set"}</span><span>{data.experience_level || "Experience not set"}</span><span>{data.daily_learning_minutes == null ? "Learning time not set" : `${data.daily_learning_minutes} min / day`}</span></div></div>
      <div className="border-t border-background/20 pt-5 md:border-t-0 md:border-l md:pt-0 md:pl-7"><div className="flex items-center gap-2 text-sm"><CircleCheck aria-hidden="true" size={17} /><span>{data.onboarding_completed ? "Onboarding complete" : "Onboarding incomplete"}</span></div><div className="mt-4 flex items-center justify-between gap-4 text-sm"><span>Profile completion</span><strong>{formatScore(data.profile_completion_percentage)}</strong></div><div className="mt-3 rounded-full bg-background p-1"><Progress value={data.profile_completion_percentage} label="Profile completion" /></div>{data.missing_profile_fields.length > 0 && <p className="mt-3 text-xs leading-6 text-highlight">Still needed: {data.missing_profile_fields.map(profileLabel).join(", ")}.</p>}</div>
    </SystemPanel>
    <div className="grid grid-cols-2 gap-4 xl:grid-cols-4">{metrics.map(({ label, value, icon: Icon, note }) => <SystemPanel key={label} className="min-w-0 bg-background p-4 sm:p-6"><div className="flex items-center justify-between gap-2"><h2 className="text-sm text-muted">{label}</h2><Icon size={18} aria-hidden="true" className="shrink-0 text-primary" /></div><p className="mt-4 break-words text-2xl font-semibold tracking-tight sm:text-3xl">{value}</p><p className="mt-2 text-xs leading-5 text-muted">{note}</p></SystemPanel>)}</div>
    <div className="grid gap-6 xl:grid-cols-[1.3fr_1fr]">
      <SystemPanel className="min-w-0 bg-background"><TerminalLabel>Match history</TerminalLabel><h2 className="mt-2 text-xl font-medium">Your recent scores</h2><p className="mt-2 text-xs leading-5 text-muted">Up to five recent analyses, oldest first. Scores are out of 100.</p>{data.score_trend.length === 0 ? <Empty>Your score history will appear after your first analysis.</Empty> : <ol aria-label="Recent analysis scores" className="mt-6 space-y-4">{data.score_trend.map((point, index) => <li key={point.analysis_id}><div className="mb-2 flex items-center justify-between gap-3 text-xs"><span className="text-muted">{index + 1}. <time dateTime={point.created_at}>{formatDate(point.created_at)}</time></span><strong>{formatScore(point.match_score)}</strong></div>{point.match_score === null ? <div className="h-2 rounded-full border border-dashed border-border" aria-hidden="true" /> : <Progress value={point.match_score} label={`Analysis ${index + 1} match score`} />}</li>)}</ol>}</SystemPanel>
      <SystemPanel className="min-w-0"><TerminalLabel>Learning focus</TerminalLabel><h2 className="mt-2 text-xl font-medium">Top skill gaps</h2>{data.top_skill_gaps.length === 0 ? <Empty>{data.latest_analysis ? "No skill gaps were reported by your latest analysis." : "Your next learning priorities will appear after an analysis."}</Empty> : <ul className="mt-5 space-y-3">{data.top_skill_gaps.map((gap, index) => <li key={`${gap.skill}-${index}`} className="rounded-xl border border-border bg-background p-4"><div className="flex flex-wrap items-center justify-between gap-2"><h3 className="break-words font-medium">{gap.skill}</h3><span className="rounded-full bg-surface-strong px-3 py-1 font-mono text-[10px] uppercase text-primary">{gap.priority} priority</span></div>{gap.requirement_level && <p className="mt-2 text-xs text-muted">Requirement: {gap.requirement_level}</p>}</li>)}</ul>}</SystemPanel>
      <SystemPanel className="min-w-0"><TerminalLabel>Your learning plan</TerminalLabel><h2 className="mt-2 text-xl font-medium">Active roadmap</h2>{!data.active_roadmap ? <Empty>No active roadmap yet. Your learning plan will appear here when one is available.</Empty> : <div className="mt-5"><h3 className="break-words text-lg font-medium">{data.active_roadmap.title}</h3><p className="mt-2 font-mono text-[10px] uppercase tracking-widest text-muted">{data.active_roadmap.status.replaceAll("_", " ")}</p><div className="mt-6 flex items-center justify-between gap-3 text-sm"><span>Completed</span><strong>{formatScore(data.roadmap_progress)}</strong></div><div className="mt-3"><Progress value={data.active_roadmap.progress_percentage} label="Active roadmap progress" /></div><p className="mt-4 text-xs leading-6 text-muted">Progress reflects completed items in your active roadmap.</p></div>}</SystemPanel>
      <SystemPanel className="min-w-0 bg-background"><TerminalLabel>Workspace log</TerminalLabel><h2 className="mt-2 text-xl font-medium">Recent activity</h2>{data.recent_activity.length === 0 ? <Empty>Nothing to report yet. Your latest workspace activity will appear here.</Empty> : <ol className="mt-5 divide-y divide-border">{data.recent_activity.map((activity, index) => <li key={`${activity.type}-${activity.created_at}-${index}`} className="flex gap-3 py-3"><Clock3 size={16} aria-hidden="true" className="mt-1 shrink-0 text-primary" /><div className="min-w-0"><p className="break-words text-sm">{activity.title}</p><p className="mt-1 text-xs text-muted"><span className="capitalize">{activity.type.replaceAll("_", " ")}</span> · <time dateTime={activity.created_at}>{formatDate(activity.created_at)}</time></p></div></li>)}</ol>}</SystemPanel>
    </div>
    <p className="text-xs leading-6 text-muted">This overview reflects saved workspace data. Manage resumes, analyze roles, track your roadmap, and ask the AI career coach from the sidebar.</p>
  </div>;
}
