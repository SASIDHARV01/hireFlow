import Link from "next/link";
import type { CoachSource } from "@/features/ai-coach/schemas";
import { sourceHref, sourceLabel } from "@/features/ai-coach/schemas";

export function CoachSources({ sources }: { sources: CoachSource[] }) {
  return (
    <section aria-label="Sources used for the latest reply" className="rounded-2xl border border-primary/30 bg-surface p-5">
      <h2 className="font-medium">Grounding for the latest reply</h2>
      {sources.length === 0 ? (
        <p className="mt-3 text-sm leading-6 text-muted">
          No workspace excerpts were returned for this reply. Treat it as general guidance and verify it against your saved documents.
        </p>
      ) : (
        <>
          <p className="mt-2 text-sm leading-6 text-muted">
            The coach retrieved {sources.length} workspace {sources.length === 1 ? "excerpt" : "excerpts"}. Retrieval scores show similarity, not confidence or proof.
          </p>
          <ol className="mt-4 space-y-3">
            {sources.map((source, index) => {
              const href = sourceHref(source);
              return (
                <li key={`${source.document_type}-${source.document_id}-${index}`} className="min-w-0 rounded-xl border border-border bg-background p-4">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <p className="font-mono text-xs uppercase text-primary">
                      Source {index + 1} · {sourceLabel(source.document_type)}
                    </p>
                    {source.score !== null && <span className="text-xs text-muted">Retrieval score {source.score.toFixed(3)}</span>}
                  </div>
                  <p className="mt-3 max-h-40 overflow-auto whitespace-pre-wrap break-words text-sm leading-6">
                    {source.text || "No excerpt text was returned."}
                  </p>
                  {href && <Link href={href} className="mt-3 inline-block text-sm text-primary underline">Open source area</Link>}
                </li>
              );
            })}
          </ol>
        </>
      )}
      <p className="mt-4 text-xs leading-5 text-muted">
        Source details accompany the live reply but are not stored in conversation history by the current API.
      </p>
    </section>
  );
}
