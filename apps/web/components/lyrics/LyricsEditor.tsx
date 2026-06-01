"use client";

import { useState, useEffect } from "react";
import { lyricsApi } from "@/lib/api";
import type { LyricSection, LyricLine, LyricAnalysis } from "@/types/lyrics";
import { SECTION_TYPES } from "@/lib/constants";
import { DENSITY_COLORS } from "@/lib/constants";
import SyllableBadge from "./SyllableBadge";

interface Props {
  projectId: string;
  section: LyricSection | null;
  lyricAnalysis: LyricAnalysis | null;
  onSectionUpdated: (section: LyricSection) => void;
  onAnalyze: (sectionId: string) => void;
}

export default function LyricsEditor({
  projectId,
  section,
  lyricAnalysis,
  onSectionUpdated,
  onAnalyze,
}: Props) {
  const [lines, setLines] = useState<LyricLine[]>([]);
  const [rawText, setRawText] = useState("");
  const [mode, setMode] = useState<"bars" | "raw">("bars");
  const [saving, setSaving] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);

  useEffect(() => {
    if (section) {
      setLines(section.lyrics || []);
      setRawText((section.lyrics || []).map((l) => l.text).join("\n"));
    } else {
      setLines([]);
      setRawText("");
    }
  }, [section]);

  async function save() {
    if (!section) return;
    setSaving(true);
    try {
      const res = await lyricsApi.update(projectId, section.id, { lyrics: lines });
      onSectionUpdated(res.data);
    } finally {
      setSaving(false);
    }
  }

  async function importFromRaw() {
    const newLines = rawText
      .split("\n")
      .map((text, i) => ({
        bar_number: i + 1,
        text: text.trim(),
        syllable_count: undefined,
        rhyme_group: undefined,
      }))
      .filter((l) => l.text.length > 0);
    setLines(newLines);
    setMode("bars");
  }

  async function analyze() {
    if (!section) return;
    setAnalyzing(true);
    try {
      await save();
      onAnalyze(section.id);
    } finally {
      setAnalyzing(false);
    }
  }

  function updateLine(index: number, text: string) {
    setLines((prev) =>
      prev.map((l, i) => (i === index ? { ...l, text } : l))
    );
  }

  function addLine() {
    setLines((prev) => [
      ...prev,
      { bar_number: prev.length + 1, text: "" },
    ]);
  }

  function removeLine(index: number) {
    setLines((prev) =>
      prev
        .filter((_, i) => i !== index)
        .map((l, i) => ({ ...l, bar_number: i + 1 }))
    );
  }

  const syllableMap: Record<number, number> = {};
  const rhymeMap: Record<number, string> = {};

  if (lyricAnalysis?.syllable_counts) {
    for (const item of lyricAnalysis.syllable_counts) {
      syllableMap[item.bar_number] = item.estimated_syllables;
    }
  }
  if (lyricAnalysis?.rhyme_groups?.bar_rhyme_groups) {
    for (const [barNum, group] of Object.entries(lyricAnalysis.rhyme_groups.bar_rhyme_groups)) {
      rhymeMap[parseInt(barNum)] = group as string;
    }
  }

  if (!section) {
    return (
      <div className="flex-1 flex flex-col items-center justify-center text-gray-600 text-sm gap-2 p-8">
        <p className="text-2xl">✍️</p>
        <p>No section selected.</p>
        <p className="text-xs text-center">Use the AI panel on the right to generate a verse or hook, or select a section from the left panel.</p>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-full">
      {/* Section header */}
      <div className="flex items-center gap-3 px-5 py-3 border-b border-[#2E2E3E]">
        <span className="text-xs text-gray-500">
          {section.title || section.section_type} · {lines.length} bars
          {section.ai_generated && (
            <span className="ml-2 px-1.5 py-0.5 rounded bg-brand/10 text-brand-light text-xs border border-brand/20">AI</span>
          )}
        </span>
        <div className="flex-1" />
        <div className="flex gap-2">
          <button
            onClick={() => setMode(mode === "bars" ? "raw" : "bars")}
            className="btn-ghost text-xs"
          >
            {mode === "bars" ? "Raw text" : "Bar view"}
          </button>
          <button onClick={analyze} className="btn-secondary text-xs" disabled={analyzing}>
            {analyzing ? "Analyzing…" : "Analyze"}
          </button>
          <button onClick={save} className="btn-primary text-xs" disabled={saving}>
            {saving ? "Saving…" : "Save"}
          </button>
        </div>
      </div>

      {/* Editor area */}
      <div className="flex-1 overflow-y-auto p-5">
        {mode === "raw" ? (
          <div className="flex flex-col gap-3">
            <p className="text-xs text-gray-500">Paste or type your lyrics below. Each line = one bar.</p>
            <textarea
              className="input font-mono text-sm resize-none"
              rows={20}
              value={rawText}
              onChange={(e) => setRawText(e.target.value)}
              placeholder="Paste your lyrics here, one line per bar…"
            />
            <button className="btn-primary" onClick={importFromRaw}>
              Import as bars
            </button>
          </div>
        ) : (
          <div className="flex flex-col gap-1">
            {lines.map((line, i) => {
              const syllables = syllableMap[line.bar_number];
              const rhymeGroup = rhymeMap[line.bar_number];
              const densityColor = syllables
                ? syllables < 8 ? "text-blue-400"
                : syllables < 12 ? "text-green-400"
                : syllables < 16 ? "text-yellow-400"
                : syllables < 20 ? "text-orange-400"
                : "text-red-400"
                : "";

              return (
                <div key={i} className="flex items-start gap-2 group">
                  <span className="text-xs text-gray-600 font-mono pt-2.5 w-6 shrink-0 text-right">
                    {line.bar_number}
                  </span>
                  {rhymeGroup && (
                    <span className="mt-2.5 text-xs font-mono text-brand-light w-5 shrink-0 text-center">
                      {rhymeGroup}
                    </span>
                  )}
                  <input
                    type="text"
                    value={line.text}
                    onChange={(e) => updateLine(i, e.target.value)}
                    className="flex-1 bg-transparent border-b border-[#2E2E3E] focus:border-brand px-1 py-2 text-sm text-gray-200 outline-none transition-colors font-mono"
                    placeholder={`Bar ${line.bar_number}…`}
                  />
                  {syllables !== undefined && (
                    <SyllableBadge count={syllables} colorClass={densityColor} />
                  )}
                  <button
                    onClick={() => removeLine(i)}
                    className="mt-2 text-gray-700 hover:text-red-400 text-xs opacity-0 group-hover:opacity-100 transition-opacity"
                  >
                    ×
                  </button>
                </div>
              );
            })}
            <button
              onClick={addLine}
              className="mt-4 text-xs text-gray-600 hover:text-gray-400 transition-colors flex items-center gap-1"
            >
              + Add bar
            </button>
          </div>
        )}
      </div>

      {/* Performance notes */}
      {section.performance_suggestions && section.performance_suggestions.length > 0 && (
        <div className="px-5 py-3 border-t border-[#2E2E3E] bg-[#1A1A23]">
          <p className="label mb-2">Performance notes</p>
          <ul className="flex flex-col gap-1">
            {section.performance_suggestions.map((note, i) => (
              <li key={i} className="text-xs text-gray-400 flex items-start gap-2">
                <span className="text-brand mt-0.5">•</span>
                {note}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
