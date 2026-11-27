"use client";

import Link from "next/link";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { useForm, useWatch } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { MessageSquarePlus, Send, Trash2 } from "lucide-react";
import { sessionRequest } from "@/features/auth/api";
import { useQueryAuth, queryRetry } from "@/lib/auth/query";
import {
  coachDate,
  coachMessageSchema,
  type ChatResponse,
  type ChatSessionDetail,
  type ChatSessionSummary,
  type CoachSource,
} from "@/features/ai-coach/schemas";
import { CoachSources } from "@/features/ai-coach/components/coach-sources";
import { Button, buttonStyles } from "@/components/ui/button";
import { SystemPanel } from "@/components/ui/system-panel";
import { TerminalLabel } from "@/components/ui/terminal-label";
import { cn } from "@/lib/utils";

type MessageValues = { message: string };
type LatestGrounding = { response: string; sources: CoachSource[] };

const suggestions = [
  "What are the highest-priority gaps in my latest analysis?",
  "Which roadmap step should I focus on next, and why?",
  "How can I make my resume evidence stronger for my target role?",
];

export function CoachWorkspace({ userId, sessionId }: { userId: string; sessionId?: string }) {
  const router = useRouter();
  const client = useQueryClient();
  const [confirmDelete, setConfirmDelete] = useState(false);
  const form = useForm<MessageValues>({
    resolver: zodResolver(coachMessageSchema),
    defaultValues: { message: "" },
  });
  const messageValue = useWatch({ control: form.control, name: "message" });

  const sessions = useQuery({
    queryKey: ["coach-sessions", userId],
    queryFn: ({ signal }) => sessionRequest<ChatSessionSummary[]>("/api/ai-coach/sessions", { signal }),
    retry: queryRetry,
  });
  const conversation = useQuery({
    queryKey: ["coach-session", userId, sessionId],
    queryFn: ({ signal }) => sessionRequest<ChatSessionDetail>(`/api/ai-coach/sessions/${sessionId}`, { signal }),
    enabled: !!sessionId,
    retry: queryRetry,
  });

  const chat = useMutation({
    mutationFn: (values: MessageValues) => sessionRequest<ChatResponse>("/api/ai-coach/chat", {
      method: "POST",
      body: JSON.stringify({ message: values.message.trim(), session_id: sessionId ?? null }),
    }),
    onSuccess: async data => {
      client.setQueryData<LatestGrounding>(["coach-grounding", userId, data.session_id], {
        response: data.response,
        sources: data.sources,
      });
      form.reset();
      await Promise.all([
        client.invalidateQueries({ queryKey: ["coach-sessions", userId] }),
        client.invalidateQueries({ queryKey: ["coach-session", userId, data.session_id] }),
      ]);
      if (!sessionId) router.replace(`/coach/${data.session_id}`);
    },
  });

  const remove = useMutation({
    mutationFn: () => sessionRequest<void>(`/api/ai-coach/sessions/${sessionId}`, { method: "DELETE" }),
    onSuccess: async () => {
      client.removeQueries({ queryKey: ["coach-session", userId, sessionId] });
      client.removeQueries({ queryKey: ["coach-grounding", userId, sessionId] });
      await client.invalidateQueries({ queryKey: ["coach-sessions", userId] });
      router.replace("/coach");
    },
  });

  const expired = useQueryAuth(sessions.error, conversation.error, chat.error, remove.error);
  if (expired) return <p role="status">Returning to sign in…</p>;

  const grounding = sessionId
    ? client.getQueryData<LatestGrounding>(["coach-grounding", userId, sessionId])
    : undefined;
  const messages = conversation.data?.messages ?? [];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <TerminalLabel>{"// 06 / AI career coach"}</TerminalLabel>
          <h1 className="mt-3 text-3xl font-semibold">Ask with your workspace in context.</h1>
          <p className="mt-3 max-w-3xl text-sm leading-7 text-muted">
            Get guidance grounded in your saved resume, target roles, analyses, and roadmap. Review the retrieved excerpts before relying on a reply.
          </p>
        </div>
        <Link href="/coach" className={buttonStyles("secondary")}><MessageSquarePlus size={16} aria-hidden="true" />New conversation</Link>
      </div>

      <div className="grid min-w-0 gap-6 xl:grid-cols-[300px_minmax(0,1fr)]">
        <SystemPanel className="min-w-0 bg-background xl:self-start">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-xl font-medium">Conversations</h2>
            <Button variant="secondary" className="px-3" disabled={sessions.isFetching} onClick={() => sessions.refetch()}>Refresh</Button>
          </div>
          {sessions.isPending && <p role="status" className="mt-4 text-sm">Loading conversations…</p>}
          {sessions.isError && <p role="alert" className="mt-4 text-sm text-danger">{sessions.error.message}{sessions.data ? " Showing previously loaded conversations." : ""}</p>}
          {sessions.data?.length === 0 && <p className="mt-4 text-sm leading-6 text-muted">No conversations yet. Ask your first question to create one.</p>}
          <nav aria-label="Coach conversation history" className="mt-4 space-y-2">
            {sessions.data?.map(session => (
              <Link
                key={session.id}
                href={`/coach/${session.id}`}
                aria-current={session.id === sessionId ? "page" : undefined}
                className={cn("block min-w-0 rounded-xl border border-border p-4", session.id === sessionId ? "bg-surface-strong" : "bg-background hover:bg-surface")}
              >
                <span className="block truncate text-sm font-medium" title={session.title || "Untitled conversation"}>{session.title || "Untitled conversation"}</span>
                <span className="mt-2 block text-xs text-muted">Updated {coachDate(session.updated_at)} UTC</span>
              </Link>
            ))}
          </nav>
        </SystemPanel>

        <SystemPanel className="min-w-0 bg-background">
          <div className="flex flex-wrap items-start justify-between gap-3 border-b border-border pb-5">
            <div className="min-w-0">
              <TerminalLabel>{sessionId ? "Saved conversation" : "New conversation"}</TerminalLabel>
              <h2 className="mt-2 break-words text-xl font-medium">{conversation.data?.title || "Career guidance"}</h2>
            </div>
            {sessionId && <Button variant="secondary" disabled={remove.isPending} onClick={() => setConfirmDelete(value => !value)}><Trash2 size={15} aria-hidden="true" />Delete</Button>}
          </div>

          {confirmDelete && sessionId && (
            <div role="group" aria-label="Confirm conversation deletion" className="mt-5 rounded-xl border border-danger p-4">
              <h3 className="font-medium">Delete this conversation?</h3>
              <p className="mt-2 text-sm leading-6">This permanently removes the session and its message history.</p>
              <div className="mt-4 flex flex-wrap gap-2">
                <Button disabled={remove.isPending} onClick={() => remove.mutate()}>{remove.isPending ? "Deleting…" : "Confirm deletion"}</Button>
                <Button variant="secondary" disabled={remove.isPending} onClick={() => setConfirmDelete(false)}>Cancel</Button>
              </div>
              {remove.isError && <p role="alert" className="mt-3 text-sm text-danger">{remove.error.message}</p>}
            </div>
          )}

          {conversation.isPending && sessionId && <p role="status" className="py-8">Loading conversation…</p>}
          {conversation.isError && sessionId && (
            <div className="py-8">
              <p role="alert" className="text-danger">{conversation.error.message}{conversation.data ? " Showing the last loaded messages." : ""}</p>
              <Button variant="secondary" className="mt-3" onClick={() => conversation.refetch()}>Retry conversation</Button>
            </div>
          )}

          {!sessionId && !chat.isPending && (
            <div className="py-8">
              <h3 className="text-2xl font-medium">What would help you move forward?</h3>
              <p className="mt-3 text-sm leading-7 text-muted">Start with a specific question. The coach will search only your workspace context and distinguish saved evidence from general advice.</p>
              <div className="mt-5 flex flex-wrap gap-2">
                {suggestions.map(suggestion => <Button key={suggestion} variant="secondary" className="h-auto text-left" onClick={() => form.setValue("message", suggestion, { shouldValidate: true })}>{suggestion}</Button>)}
              </div>
            </div>
          )}

          {messages.length > 0 && (
            <ol aria-label="Conversation messages" className="max-h-[38rem] space-y-4 overflow-auto py-6 pr-1">
              {messages.map(message => (
                <li key={message.id} className={cn("max-w-[92%] rounded-2xl border p-4 sm:max-w-[82%]", message.role === "user" ? "ml-auto border-primary/30 bg-primary text-background" : "mr-auto border-border bg-surface")}>
                  <p className="mb-2 font-mono text-[10px] uppercase opacity-70">{message.role === "user" ? "You" : "HireFlow coach"} · {coachDate(message.created_at)} UTC</p>
                  <p className="whitespace-pre-wrap break-words text-sm leading-7">{message.content}</p>
                </li>
              ))}
            </ol>
          )}

          {chat.isPending && (
            <div role="status" className="my-5 rounded-2xl border border-border bg-surface p-5">
              <p className="font-medium">Reviewing your workspace context…</p>
              <p className="mt-2 animate-pulse text-sm text-muted">Retrieving relevant excerpts and drafting a grounded reply.</p>
            </div>
          )}

          {grounding && <div className="my-5"><CoachSources sources={grounding.sources} /></div>}

          <form className="mt-5 border-t border-border pt-5" onSubmit={form.handleSubmit(values => chat.mutate(values))}>
            <label htmlFor="coach-message" className="block text-sm font-medium">Message the coach</label>
            <textarea
              id="coach-message"
              rows={4}
              maxLength={5000}
              disabled={chat.isPending || remove.isPending}
              {...form.register("message", { onChange: () => chat.reset() })}
              aria-invalid={!!form.formState.errors.message}
              aria-describedby="coach-message-help coach-message-error"
              placeholder="Ask about your resume, match results, skill gaps, or roadmap…"
              className="mt-2 w-full resize-y rounded-xl border border-border bg-background p-4 text-sm leading-7 placeholder:text-muted aria-invalid:border-danger"
            />
            <div className="mt-2 flex flex-wrap justify-between gap-2 text-xs text-muted">
              <p id="coach-message-help">2–5,000 characters. Relevant workspace excerpts and recent messages are sent to the configured Gemini provider; the full answer returns at once.</p>
              <p>{messageValue.length}/5,000</p>
            </div>
            <p id="coach-message-error" role="alert" className="mt-2 text-sm text-danger">{form.formState.errors.message?.message}</p>
            {chat.isError && <p role="alert" className="mt-3 text-sm text-danger">{chat.error.message} Your message was not added. You can try again.</p>}
            <Button type="submit" className="mt-4" disabled={chat.isPending || remove.isPending}><Send size={16} aria-hidden="true" />{chat.isPending ? "Coach is thinking…" : "Send message"}</Button>
          </form>
        </SystemPanel>
      </div>
    </div>
  );
}
