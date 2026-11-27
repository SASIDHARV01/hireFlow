"use client";
import Link from "next/link";
import { Button, buttonStyles } from "@/components/ui/button";

export default function ErrorPage({ reset }: { error: Error; reset: () => void }) {
  return <main id="main-content" role="alert" className="mx-auto max-w-lg px-5 py-20"><h1 className="text-3xl font-semibold">HireFlow is temporarily unavailable.</h1><p className="my-5 leading-7 text-muted">Please try again in a moment. Your saved workspace has not been changed.</p><div className="flex flex-wrap gap-3"><Button onClick={reset}>Try again</Button><Link href="/" className={buttonStyles("secondary")}>Return home</Link></div></main>;
}
