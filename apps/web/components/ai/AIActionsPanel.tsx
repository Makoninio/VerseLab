"use client";

import { useState } from "react";
import { lyricsApi } from "@/lib/api";
import type { LyricSection } from "@/types/lyrics";
import type { AudioAnalysis } from "@/types/audio";
import { SECTION_TYPES, FLOW_MODES } from "@/lib/constants";

interface Props {
  projectId: string;
  activeSection: LyricSection | null;
  analysis: AudioAnalysis | null;
  onGenerated: (section: LyricSection) => void;
}

type Tab = "generate" | "rewrite";

export default function AIActionsPanel({ projectId, activeSection, analysis, onGenerated }: Props) {
  const [tab, setTab] = useState<Tab>("generate");
  const [sectionType, setSectionType] = useState("verse");
  const [lineCount, setLineCount] = useState(16);
  const [theme, setTheme] = useState("");
  const [instructions, setInstructions] = useState("");
  const [explicit, setExplicit] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function generate() {
    setError("");
    setLoading(true);
    try {
      const res = await lyricsApi.generate(projectId, {
        section_type: sectionType,
        line_count: lineCount,
        theme: theme || undefined,
        instructions: instructions || undefined,
        explicit_allowed: explicit,
      });
      onGenerated(res.data);
    } catch {
      setError("Generation failed. Try again.");
    } finally {
      setLoading(false);
    }
  }

  async function rewrite() {
    if (!activeSection) return;
    setError("");
    setLoading(true);
    try {
      const res = await lyricsApi.rewrite(projectId, {
        section_id: activeSection.id,
        instructions: instructions || undefined,
        explicit_allowed: explicit,
      });
      onGenerated(res.data);
    } catch {
      setError("Rewrite failed. Try again.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex flex-col gap-3">
      <p className="label">AI Actions</p>

      {/* Tabs */}
      <div className="flex border border-[#2E2E3E] rounded-lg overflow-hidden text-xs">
        {(["generate", "rewrite"] as Tab[]).map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`flex-1 py-2 font-medium capitalize transition-colors ${
              tab === t ? "bg-brand text-white" : "text-gray-500 hover:text-white"
            }`}
          >
            {t}
          </button>
        ))}
      </div>

      {tab === "generate" && (
        <div className="flex flex-col gap-3">
          <div>
            <label className="label">Section type</label>
            <select
              className="input text-xs"
              value={sectionType}
              onChange={(e) => setSectionType(e.target.value)}
            >
              {SECTION_TYPES.map((s) => (
                <option key={s.value} value={s.value}>{s.label}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="label">Bar count</label>
            <select
              className="input text-xs"
              value={lineCount}
              onChange={(e) => setLineCount(Number(e.target.value))}
            >
              {[4, 8, 12, 16, 24, 32].map((n) => (
                <option key={n} value={n}>{n} bars</option>
              ))}
            </select>
          </div>
          <div>
            <label className="label">Theme / topic</label>
            <input
              className="input text-xs"
              placeholder="e.g. resilience, late nights…"
              value={theme}
              onChange={(e) => setTheme(e.target.value)}
            />
          </div>
        </div>
      )}

      {tab === "rewrite" && (
        <div>
          {!activeSection ? (
            <p className="text-xs text-gray-600">Select a section to rewrite.</p>
          ) : (
            <p className="text-xs text-gray-500">
              Rewriting: <span className="text-white">{activeSection.title || activeSection.section_type}</span>
            </p>
          )}
        </div>
      )}

      {/* Shared options */}
      <div>
        <label className="label">Instructions</label>
        <textarea
          className="input text-xs resize-none"
          rows={2}
          placeholder="e.g. more internal rhymes, darker tone…"
          value={instructions}
          onChange={(e) => setInstructions(e.target.value)}
        />
      </div>
      <label className="flex items-center gap-2 cursor-pointer">
        <input
          type="checkbox"
          checked={explicit}
          onChange={(e) => setExplicit(e.target.checked)}
          className="accent-brand"
        />
        <span className="text-xs text-gray-400">Allow explicit content</span>
      </label>

      {error && <p className="text-red-400 text-xs">{error}</p>}

      <button
        className="btn-primary text-xs w-full"
        onClick={tab === "generate" ? generate : rewrite}
        disabled={loading || (tab === "rewrite" && !activeSection)}
      >
        {loading ? "Generating…" : tab === "generate" ? "Generate" : "Rewrite"}
      </button>
    </div>
  );
}
