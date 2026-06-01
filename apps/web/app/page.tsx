"use client";

import Link from "next/link";

export default function LandingPage() {
  return (
    <main className="min-h-screen flex flex-col">
      {/* Nav */}
      <nav className="flex items-center justify-between px-8 py-5 border-b border-[#2E2E3E]">
        <span className="text-xl font-bold tracking-tight text-white">
          Verse<span className="text-brand">Lab</span>
        </span>
        <div className="flex gap-3">
          <Link href="/login" className="btn-ghost text-sm">
            Log in
          </Link>
          <Link href="/signup" className="btn-primary text-sm">
            Get started
          </Link>
        </div>
      </nav>

      {/* Hero */}
      <section className="flex-1 flex flex-col items-center justify-center text-center px-6 py-24 gap-8">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-brand/10 border border-brand/20 text-brand text-xs font-medium">
          AI-assisted music creation
        </div>

        <h1 className="text-5xl md:text-6xl font-bold text-white leading-tight max-w-3xl">
          Finish songs faster with your{" "}
          <span className="bg-gradient-to-r from-brand-light to-brand bg-clip-text text-transparent">
            AI co-writer
          </span>
        </h1>

        <p className="text-gray-400 text-lg md:text-xl max-w-xl">
          VerseLab helps artists write better lyrics, find stronger flows, build
          hooks, and shape songs around their beats.
        </p>

        <Link
          href="/signup"
          className="btn-primary text-base px-8 py-3 rounded-xl shadow-lg shadow-brand/20"
        >
          Start a project
        </Link>

        {/* Feature grid */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-12 w-full max-w-4xl text-left">
          {[
            {
              icon: "🎵",
              title: "Beat Analysis",
              body: "Upload any beat. Get BPM, key, energy, and automatic section detection.",
            },
            {
              icon: "✍️",
              title: "AI Lyric Engine",
              body: "Generate verses, hooks, and ad-libs tailored to your genre, mood, and tempo.",
            },
            {
              icon: "📊",
              title: "FlowFit Score",
              body: "See how well your lyrics fit the beat — bar by bar — with actionable feedback.",
            },
          ].map((f) => (
            <div key={f.title} className="card p-5 flex flex-col gap-2">
              <span className="text-2xl">{f.icon}</span>
              <h3 className="font-semibold text-white">{f.title}</h3>
              <p className="text-sm text-gray-400">{f.body}</p>
            </div>
          ))}
        </div>
      </section>

      <footer className="text-center text-xs text-gray-600 py-6 border-t border-[#2E2E3E]">
        VerseLab MVP &mdash; Built for independent artists
      </footer>
    </main>
  );
}
