"use client";

import { useState } from "react";
import { projectsApi } from "@/lib/api";
import type { Project } from "@/types/project";
import { GENRES, MOODS } from "@/lib/constants";

interface Props {
  project: Project;
  onUpdated: (project: Project) => void;
}

export default function ProjectSettingsPanel({ project, onUpdated }: Props) {
  const [title, setTitle] = useState(project.title);
  const [genre, setGenre] = useState(project.genre || "");
  const [bpm, setBpm] = useState(project.bpm?.toString() || "");
  const [key, setKey] = useState(project.musical_key || "");
  const [mood, setMood] = useState<string[]>(project.mood || []);
  const [saving, setSaving] = useState(false);

  async function save() {
    setSaving(true);
    try {
      const res = await projectsApi.update(project.id, {
        title: title || project.title,
        genre: genre || undefined,
        bpm: bpm ? parseFloat(bpm) : undefined,
        musical_key: key || undefined,
        mood: mood.length > 0 ? mood : undefined,
      });
      onUpdated(res.data);
    } finally {
      setSaving(false);
    }
  }

  function toggleMood(m: string) {
    setMood((prev) =>
      prev.includes(m) ? prev.filter((x) => x !== m) : [...prev, m]
    );
  }

  return (
    <div className="flex flex-col gap-4">
      <div>
        <label className="label">Title</label>
        <input
          className="input text-xs"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
        />
      </div>
      <div>
        <label className="label">Genre</label>
        <select
          className="input text-xs"
          value={genre}
          onChange={(e) => setGenre(e.target.value)}
        >
          <option value="">Select genre…</option>
          {GENRES.map((g) => <option key={g} value={g}>{g}</option>)}
        </select>
      </div>
      <div>
        <label className="label">BPM</label>
        <input
          type="number"
          className="input text-xs"
          value={bpm}
          onChange={(e) => setBpm(e.target.value)}
          placeholder="e.g. 140"
          min={60}
          max={250}
        />
      </div>
      <div>
        <label className="label">Key</label>
        <input
          className="input text-xs"
          value={key}
          onChange={(e) => setKey(e.target.value)}
          placeholder="e.g. F minor"
        />
      </div>
      <div>
        <label className="label">Mood</label>
        <div className="flex flex-wrap gap-1.5 mt-1">
          {MOODS.map((m) => (
            <button
              key={m}
              onClick={() => toggleMood(m)}
              className={`text-xs px-2 py-0.5 rounded-full border transition-colors ${
                mood.includes(m)
                  ? "border-brand bg-brand/10 text-brand-light"
                  : "border-[#2E2E3E] text-gray-500 hover:border-gray-500"
              }`}
            >
              {m}
            </button>
          ))}
        </div>
      </div>
      <button onClick={save} className="btn-primary text-xs w-full" disabled={saving}>
        {saving ? "Saving…" : "Save settings"}
      </button>
    </div>
  );
}
