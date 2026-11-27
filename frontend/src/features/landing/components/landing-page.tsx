"use client";

import Link from "next/link";
import { motion, useReducedMotion } from "framer-motion";
import {
  ArrowRight,
  BarChart3,
  Bot,
  Check,
  FileSearch,
  Gauge,
  Route,
  ScanSearch,
  Sparkles,
  Target,
} from "lucide-react";
import { IntroSequence } from "@/features/landing/components/intro-sequence";
import { buttonStyles } from "@/components/ui/button";
import { StatusDot } from "@/components/ui/status-dot";
import { TerminalLabel } from "@/components/ui/terminal-label";
import { cn } from "@/lib/utils";

const features = [
  { icon: FileSearch, index: "01", title: "Resume intelligence", text: "Keep every version visible, extract real evidence, and compare improvements without losing your original story." },
  { icon: Target, index: "02", title: "Role context", text: "Save the exact role you want and turn a long job description into a focused target for your workspace." },
  { icon: ScanSearch, index: "03", title: "Gap analysis", text: "See matched skills, missing evidence, strengths, and prioritized gaps with scores that keep zero distinct from unavailable." },
  { icon: Route, index: "04", title: "A plan that moves", text: "Convert analysis into ordered learning steps, update progress, and keep the next useful action close." },
];

const steps = [
  { number: "01", title: "Bring your signal", text: "Add your resume and the role you are moving toward." },
  { number: "02", title: "Read the distance", text: "HireFlow maps evidence, matches, gaps, and learning priorities." },
  { number: "03", title: "Move with context", text: "Follow a roadmap and ask a coach grounded in your own workspace." },
];

function Reveal({ children, className, delay = 0 }: { children: React.ReactNode; className?: string; delay?: number }) {
  const reduceMotion = useReducedMotion();
  return <motion.div initial={reduceMotion ? false : { opacity: 0, y: 24 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true, margin: "-80px" }} transition={{ duration: 0.65, delay, ease: [0.22, 1, 0.36, 1] }} className={className}>{children}</motion.div>;
}

function SectionHeading({ label, title, text }: { label: string; title: string; text: string }) {
  return <div className="max-w-2xl"><TerminalLabel>{label}</TerminalLabel><h2 className="mt-4 text-3xl font-semibold tracking-[-0.04em] sm:text-5xl">{title}</h2><p className="mt-5 text-base leading-8 text-muted sm:text-lg">{text}</p></div>;
}

export function LandingPage() {
  return (
    <>
      <IntroSequence />
      <div className="mx-auto w-full max-w-7xl overflow-x-clip px-5 pb-12 pt-14 sm:pt-20">
        <section className="grid min-h-[76vh] items-center gap-14 py-12 lg:grid-cols-[1.03fr_.97fr] lg:py-16">
          <Reveal>
            <div className="inline-flex items-center gap-3 rounded-full border border-border bg-background/70 px-4 py-2"><StatusDot label="CAREER INTELLIGENCE / ONLINE" /></div>
            <h1 className="mt-7 max-w-4xl text-5xl font-semibold leading-[.98] tracking-[-0.065em] sm:text-7xl lg:text-[5.4rem]">
              Turn career uncertainty into <span className="text-primary">a system.</span>
            </h1>
            <p className="mt-7 max-w-2xl text-lg leading-8 text-muted sm:text-xl">HireFlow connects your resume, target role, skill gaps, learning roadmap, and grounded AI guidance in one calm workspace.</p>
            <div className="mt-9 flex flex-wrap gap-3">
              <Link href="/register" className={cn(buttonStyles(), "px-6")}>Build your workspace <ArrowRight size={17} aria-hidden="true" /></Link>
              <Link href="/login" className={buttonStyles("secondary")}>Sign in</Link>
            </div>
            <div className="mt-10 flex flex-wrap gap-x-7 gap-y-3 border-t border-border pt-5 font-mono text-[10px] uppercase tracking-[0.13em] text-muted">
              <span className="inline-flex items-center gap-2"><span className="size-1.5 rounded-full bg-primary" />Evidence aware</span>
              <span className="inline-flex items-center gap-2"><span className="size-1.5 rounded-full bg-primary" />Workspace grounded</span>
              <span className="inline-flex items-center gap-2"><span className="size-1.5 rounded-full bg-primary" />Action oriented</span>
            </div>
          </Reveal>

          <Reveal delay={0.12} className="relative">
            <div aria-hidden="true" className="absolute -inset-8 -z-10 rounded-full bg-primary/10 blur-3xl" />
            <div className="soft-glow overflow-hidden rounded-[2rem] border border-border bg-background/90">
              <div className="flex items-center justify-between border-b border-border px-5 py-4">
                <TerminalLabel>Career signal map</TerminalLabel>
                <span className="font-mono text-[10px] text-primary">LIVE MODEL</span>
              </div>
              <div className="relative min-h-[31rem] overflow-hidden p-5 sm:p-8">
                <div aria-hidden="true" className="absolute inset-0 opacity-70 [background-image:radial-gradient(var(--border)_1px,transparent_1px)] [background-size:24px_24px]" />
                <motion.div animate={{ rotate: 360 }} transition={{ duration: 22, repeat: Infinity, ease: "linear" }} aria-hidden="true" className="absolute left-1/2 top-[43%] size-64 -translate-x-1/2 -translate-y-1/2 rounded-full border border-dashed border-primary/30 sm:size-72" />
                <div className="relative z-10 mx-auto mt-14 grid size-44 place-items-center rounded-full border border-primary/30 bg-surface shadow-[0_20px_80px_var(--glow-shadow)]">
                  <div className="text-center"><Gauge className="mx-auto text-primary" size={28} aria-hidden="true" /><p className="mt-3 font-mono text-[9px] uppercase tracking-[0.16em] text-muted">Career readiness</p><p className="mt-1 text-4xl font-semibold">74<span className="text-lg text-muted">%</span></p></div>
                </div>
                {[
                  ["Resume evidence", "18 signals", "left-4 top-6 sm:left-8"],
                  ["Target role", "Backend engineer", "right-3 top-24 sm:right-7"],
                  ["Priority gap", "Docker", "bottom-24 left-2 sm:left-8"],
                  ["Next action", "Practice deployment", "bottom-7 right-2 sm:right-7"],
                ].map(([label, value, position], index) => <motion.div key={label} initial={{ opacity: 0, scale: .92 }} whileInView={{ opacity: 1, scale: 1 }} viewport={{ once: true }} transition={{ delay: .2 + index * .1 }} className={cn("absolute z-20 max-w-[10.5rem] rounded-xl border border-border bg-background/95 p-3 shadow-sm", position)}><p className="font-mono text-[8px] uppercase tracking-[0.12em] text-muted">{label}</p><p className="mt-1 text-sm font-medium">{value}</p></motion.div>)}
                <div className="absolute inset-x-5 bottom-5 z-20 flex items-center justify-between rounded-xl border border-primary/20 bg-primary px-4 py-3 text-background sm:inset-x-8"><span className="font-mono text-[9px] uppercase tracking-[0.13em]">System recommendation</span><span className="text-sm font-medium">Close one gap at a time →</span></div>
              </div>
            </div>
          </Reveal>
        </section>

        <section id="intelligence" className="scroll-mt-32 border-t border-border py-24">
          <Reveal><SectionHeading label="// 01 / ONE CONNECTED MODEL" title="Your career data should lead somewhere." text="Each part of HireFlow feeds the next, so documents become evidence, evidence becomes direction, and direction becomes progress." /></Reveal>
          <div className="mt-12 grid gap-4 md:grid-cols-2">
            {features.map(({ icon: Icon, index, title, text }, featureIndex) => <Reveal key={title} delay={featureIndex * .06}><article className="group min-h-64 rounded-2xl border border-border bg-background/75 p-6 transition-colors hover:bg-surface sm:p-8"><div className="flex items-center justify-between"><span className="grid size-12 place-items-center rounded-xl bg-surface-strong text-primary"><Icon size={22} aria-hidden="true" /></span><span className="font-mono text-[10px] tracking-widest text-muted">{index} / 04</span></div><h3 className="mt-8 text-2xl font-medium tracking-tight">{title}</h3><p className="mt-3 max-w-xl text-sm leading-7 text-muted">{text}</p></article></Reveal>)}
          </div>
        </section>

        <section id="workflow" className="scroll-mt-32 py-24">
          <Reveal><SectionHeading label="// 02 / A CLEARER FLOW" title="From where you are to what comes next." text="A short, repeatable workflow replaces scattered notes, generic advice, and guesswork." /></Reveal>
          <div className="mt-12 grid gap-px overflow-hidden rounded-2xl border border-border bg-border lg:grid-cols-3">
            {steps.map((step, index) => <Reveal key={step.number} delay={index * .08} className="bg-background"><article className="h-full p-7 sm:p-9"><span className="font-mono text-xs text-primary">{step.number}</span><h3 className="mt-14 text-2xl font-medium">{step.title}</h3><p className="mt-3 text-sm leading-7 text-muted">{step.text}</p><div className="mt-9 flex items-center gap-2 text-xs text-primary"><Check size={15} aria-hidden="true" /> Connected to your workspace</div></article></Reveal>)}
          </div>
        </section>

        <section id="product" className="scroll-mt-32 space-y-20 py-24">
          <Reveal>
            <div className="grid gap-10 lg:grid-cols-[.72fr_1.28fr] lg:items-center">
              <SectionHeading label="// 03 / SEE THE WHOLE PICTURE" title="A dashboard that keeps the signal visible." text="Track real workspace activity, match scores, priority gaps, and roadmap progress without manufacturing certainty where data is unavailable." />
              <div className="overflow-hidden rounded-[1.75rem] border border-border bg-background shadow-[0_30px_100px_var(--glow-shadow)]">
                <div className="flex items-center justify-between border-b border-border px-5 py-4"><TerminalLabel>Workspace overview</TerminalLabel><StatusDot label="SYNCED" /></div>
                <div className="grid gap-4 p-5 sm:grid-cols-3 sm:p-7">
                  {[["RESUMES", "03"], ["ANALYSES", "08"], ["LATEST MATCH", "82%"]].map(([label, value]) => <div key={label} className="rounded-xl border border-border bg-surface p-4"><p className="font-mono text-[9px] tracking-widest text-muted">{label}</p><p className="mt-3 text-3xl font-semibold">{value}</p></div>)}
                  <div className="rounded-xl border border-border p-5 sm:col-span-2"><div className="flex justify-between text-sm"><span>Roadmap progress</span><strong>6 / 9 steps</strong></div><div className="mt-5 h-2 overflow-hidden rounded-full bg-surface-strong"><motion.div initial={{ width: 0 }} whileInView={{ width: "67%" }} viewport={{ once: true }} transition={{ duration: 1, delay: .2 }} className="h-full rounded-full bg-primary" /></div><div className="mt-6 grid grid-cols-3 gap-2">{[64, 78, 82].map((height, index) => <div key={height} className="flex h-24 items-end rounded-lg bg-surface px-2"><motion.span initial={{ height: 0 }} whileInView={{ height: `${height}%` }} viewport={{ once: true }} transition={{ delay: .2 + index * .1 }} className="w-full rounded-t bg-primary/70" /></div>)}</div></div>
                  <div className="rounded-xl border border-border bg-primary p-5 text-background"><BarChart3 size={21} aria-hidden="true" /><p className="mt-8 font-mono text-[9px] uppercase tracking-widest text-background/60">Priority signal</p><p className="mt-2 text-xl font-medium">Build deployment evidence</p></div>
                </div>
              </div>
            </div>
          </Reveal>

          <Reveal>
            <div className="grid gap-10 lg:grid-cols-[1.2fr_.8fr] lg:items-center">
              <div className="order-2 overflow-hidden rounded-[1.75rem] border border-primary/25 bg-surface shadow-[0_30px_100px_var(--glow-shadow)] lg:order-1">
                <div className="flex items-center justify-between border-b border-border px-5 py-4"><span className="inline-flex items-center gap-2 text-sm font-medium"><Bot size={18} aria-hidden="true" /> HireFlow coach</span><StatusDot label="GROUNDED" /></div>
                <div className="space-y-4 p-5 sm:p-7"><div className="ml-auto max-w-[82%] rounded-2xl bg-primary p-4 text-sm leading-6 text-background">Which skill should I prioritize for this backend role?</div><div className="max-w-[88%] rounded-2xl border border-border bg-background p-4 text-sm leading-7">Your strongest next priority is <strong>container deployment</strong>. Your role asks for Docker, while your saved resume shows API and PostgreSQL evidence but no deployment example.</div><div className="rounded-xl border border-primary/20 bg-background p-4"><p className="font-mono text-[9px] uppercase tracking-widest text-primary">Grounding / 2 excerpts</p><div className="mt-3 flex flex-wrap gap-2"><span className="rounded-full bg-surface px-3 py-1 text-xs">Resume evidence</span><span className="rounded-full bg-surface px-3 py-1 text-xs">Target role</span></div></div></div>
              </div>
              <div className="order-1 lg:order-2"><SectionHeading label="// 04 / GUIDANCE WITH CONTEXT" title="Ask a coach that can see your workspace." text="HireFlow retrieves relevant excerpts from your own saved context, shows what grounded the reply, and separates similarity from confidence." /><div className="mt-7 inline-flex items-center gap-2 text-sm text-primary"><Sparkles size={17} aria-hidden="true" /> Built for specific questions, not generic motivation</div></div>
            </div>
          </Reveal>
        </section>

        <Reveal>
          <section className="relative my-16 overflow-hidden rounded-[2rem] bg-primary px-6 py-16 text-background sm:px-12 sm:py-20 lg:px-20">
            <div aria-hidden="true" className="absolute inset-0 opacity-15 [background-image:linear-gradient(rgba(246,242,232,.25)_1px,transparent_1px),linear-gradient(90deg,rgba(246,242,232,.25)_1px,transparent_1px)] [background-size:38px_38px]" />
            <div className="relative max-w-3xl"><TerminalLabel>Ready when you are</TerminalLabel><h2 className="mt-5 text-4xl font-semibold tracking-[-0.05em] sm:text-6xl">Make your next move easier to see.</h2><p className="mt-5 max-w-2xl text-base leading-8 text-background/70 sm:text-lg">Start with what you already have. HireFlow will help you connect it to where you want to go.</p><div className="mt-8 flex flex-wrap gap-3"><Link href="/register" className={cn(buttonStyles("secondary"), "border-background/25 bg-background text-primary hover:bg-background/90")}>Create your account <ArrowRight size={17} aria-hidden="true" /></Link><Link href="/login" className="inline-flex min-h-11 items-center px-4 text-sm font-medium text-background">I already have an account</Link></div></div>
          </section>
        </Reveal>
      </div>
    </>
  );
}
