import type { Roadmap } from "../schemas";
export function RoadmapProgress({ roadmap }: { roadmap: Roadmap }) {
 const complete = roadmap.items.filter(item => item.status === "completed").length;
 return <div className="mt-4"><div className="mb-2 flex flex-wrap justify-between gap-2 text-sm"><span>{complete} of {roadmap.items.length} steps completed</span><span className="font-medium text-primary">{roadmap.progress_percentage}%</span></div><progress className="h-2 w-full overflow-hidden rounded-full [&::-webkit-progress-bar]:bg-border [&::-webkit-progress-value]:bg-primary [&::-moz-progress-bar]:bg-primary" aria-label="Roadmap completion" value={roadmap.progress_percentage} max={100} /></div>;
}
