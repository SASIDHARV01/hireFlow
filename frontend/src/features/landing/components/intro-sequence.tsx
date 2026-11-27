"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { AnimatePresence, motion, useReducedMotion } from "framer-motion";
import { Rocket } from "lucide-react";

const checkpoints = [
  { label: "RESUME", left: "14%", top: "72%", delay: 0.18 },
  { label: "ROLE", left: "36%", top: "58%", delay: 0.45 },
  { label: "GAPS", left: "60%", top: "39%", delay: 0.72 },
  { label: "PLAN", left: "81%", top: "22%", delay: 0.98 },
];

export function IntroSequence() {
  const reduceMotion = useReducedMotion();
  const [visible, setVisible] = useState(true);
  const skipButton = useRef<HTMLButtonElement>(null);
  const closeIntro = useCallback(() => {
    setVisible(false);
    window.requestAnimationFrame(() => document.getElementById("main-content")?.focus());
  }, []);

  useEffect(() => {
    skipButton.current?.focus({ preventScroll: true });
    const timer = window.setTimeout(closeIntro, reduceMotion ? 120 : 3000);
    return () => window.clearTimeout(timer);
  }, [closeIntro, reduceMotion]);

  return (
    <AnimatePresence>
      {visible && (
        <motion.div
          role="dialog"
          aria-modal="true"
          aria-labelledby="hireflow-intro-title"
          aria-describedby="hireflow-intro-description"
          initial={{ opacity: 1 }}
          exit={{ opacity: 0, scale: 1.015, filter: "blur(8px)" }}
          transition={{ duration: reduceMotion ? 0.05 : 0.5, ease: [0.22, 1, 0.36, 1] }}
          className="fixed inset-0 z-[100] grid place-items-center overflow-hidden bg-background text-primary"
        >
          <div
            aria-hidden="true"
            className="absolute inset-0 [background-image:linear-gradient(var(--grid)_1px,transparent_1px),linear-gradient(90deg,var(--grid)_1px,transparent_1px)] [background-size:42px_42px]"
          />
          <div aria-hidden="true" className="absolute left-1/2 top-1/2 size-[22rem] -translate-x-1/2 -translate-y-1/2 rounded-full bg-primary/10 blur-[100px] sm:size-[32rem]" />

          <button
            ref={skipButton}
            onClick={closeIntro}
            className="absolute right-5 top-5 z-20 min-h-11 rounded-full border border-primary/25 px-4 font-mono text-[10px] uppercase tracking-[0.16em] text-primary/80 transition-colors hover:bg-primary/10"
          >
            Skip intro
          </button>

          <div aria-hidden="true" className="absolute inset-0">
            <motion.div
              initial={{ scaleX: 0, opacity: 0 }}
              animate={reduceMotion ? { opacity: 0 } : { scaleX: 1, opacity: [0, 0.65, 0.22] }}
              transition={{ duration: 1.55, ease: [0.22, 1, 0.36, 1] }}
              className="absolute left-[4%] top-[84%] h-px w-[112%] origin-left -rotate-[32deg] bg-gradient-to-r from-transparent via-primary to-primary/20"
            />

            {checkpoints.map((checkpoint) => (
              <motion.div
                key={checkpoint.label}
                initial={{ opacity: 0, scale: 0.55 }}
                animate={reduceMotion ? { opacity: 0 } : { opacity: [0, 1, 0.35], scale: [0.55, 1.15, 1] }}
                transition={{ duration: 0.7, delay: checkpoint.delay }}
                className="absolute"
                style={{ left: checkpoint.left, top: checkpoint.top }}
              >
                <span className="absolute -inset-2 animate-ping rounded-full border border-primary/25" />
                <span className="block size-2 rounded-full bg-primary shadow-[0_0_18px_var(--primary)]" />
                <span className="absolute left-4 top-1/2 -translate-y-1/2 whitespace-nowrap font-mono text-[8px] tracking-[0.18em] text-muted sm:text-[9px]">
                  {checkpoint.label}
                </span>
              </motion.div>
            ))}

            <motion.div
              initial={{ left: "-12%", top: "88%", opacity: 0, rotate: 42, scale: 0.78 }}
              animate={reduceMotion ? { opacity: 0 } : {
                left: ["-12%", "19%", "52%", "112%"],
                top: ["88%", "70%", "45%", "-4%"],
                opacity: [0, 1, 1, 0],
                rotate: [42, 48, 48, 48],
                scale: [0.78, 1, 1, 0.86],
              }}
              transition={{ duration: 1.65, times: [0, 0.22, 0.58, 1], ease: [0.45, 0, 0.2, 1] }}
              className="absolute z-10"
            >
              <span className="absolute right-[72%] top-1/2 h-3 w-24 -translate-y-1/2 bg-gradient-to-l from-primary/70 via-accent/35 to-transparent blur-md" />
              <span className="grid size-16 place-items-center rounded-2xl border border-primary/25 bg-surface text-primary shadow-[0_16px_55px_var(--glow-shadow)] sm:size-20">
                <Rocket className="size-8 sm:size-10" strokeWidth={1.55} />
              </span>
            </motion.div>
          </div>

          <motion.div
            initial={{ opacity: 0, y: 20, scale: 0.94 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            transition={{ delay: reduceMotion ? 0 : 1.18, duration: 0.62, ease: [0.22, 1, 0.36, 1] }}
            className="relative z-10 px-5 text-center"
          >
            <motion.div
              initial={{ width: 0 }}
              animate={{ width: "4rem" }}
              transition={{ delay: reduceMotion ? 0 : 1.05, duration: 0.45 }}
              className="mx-auto mb-5 h-px bg-primary/60"
            />
            <p className="font-mono text-[9px] uppercase tracking-[0.32em] text-muted sm:text-[10px]">Your next move is ready</p>
            <h1 id="hireflow-intro-title" className="mt-3 text-5xl font-semibold tracking-[-0.06em] text-primary sm:text-7xl">
              HireFlow<span className="text-accent">.</span>
            </h1>
            <motion.p
              id="hireflow-intro-description"
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: reduceMotion ? 0 : 1.55, duration: 0.4 }}
              className="mt-3 text-sm text-muted"
            >
              Launch your career with direction.
            </motion.p>
          </motion.div>

          <motion.div
            initial={{ scaleX: 0 }}
            animate={{ scaleX: 1 }}
            transition={{ duration: reduceMotion ? 0.1 : 2.7, ease: "easeInOut" }}
            className="absolute bottom-0 left-0 h-1 w-full origin-left bg-primary"
          />
        </motion.div>
      )}
    </AnimatePresence>
  );
}
