"use client";

import { useEffect, useState, useCallback } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { projectsApi, audioApi, lyricsApi, flowfitApi } from "@/lib/api";
import { isLoggedIn, removeToken } from "@/lib/auth";
import type { Project } from "@/types/project";
import type { AudioFile, AudioAnalysis } from "@/types/audio";
import type { LyricSection, LyricAnalysis } from "@/types/lyrics";
import type { FlowFitResult } from "@/types/flowfit";
import { formatBpm, formatDuration } from "@/lib/formatters";

import AudioUploader from "@/components/audio/AudioUploader";
import WaveformViewer from "@/components/audio/WaveformViewer";
import AudioAnalysisPanel from "@/components/audio/AudioAnalysisPanel";
import LyricsEditor from "@/components/lyrics/LyricsEditor";
import AIActionsPanel from "@/components/ai/AIActionsPanel";
import FlowFitScoreCard from "@/components/flowfit/FlowFitScoreCard";
import FlowFeedbackPanel from "@/components/flowfit/FlowFeedbackPanel";
import ProjectSettingsPanel from "@/components/projects/ProjectSettingsPanel";

export default function ProjectWorkspace() {
  const params = useParams();
  const router = useRouter();
  const projectId = params.projectId as string;

  const [project, setProject] = useState<Project | null>(null);
  const [audio, setAudio] = useState<AudioFile | null>(null);
  const [analysis, setAnalysis] = useState<AudioAnalysis | null>(null);
  const [sections, setSections] = useState<LyricSection[]>([]);
  const [activeSection, setActiveSection] = useState<LyricSection | null>(null);
  const [lyricAnalysis, setLyricAnalysis] = useState<LyricAnalysis | null>(null);
  const [flowfitResult, setFlowfitResult] = useState<FlowFitResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [leftTab, setLeftTab] = useState<"settings" | "structure">("settings");

  const loadAll = useCallback(async () => {
    try {
      const [projRes, audioRes, sectionsRes] = await Promise.all([
        projectsApi.get(projectId),
        audioApi.get(projectId),
        lyricsApi.list(projectId),
      ]);
      setProject(projRes.data);
      setAudio(audioRes.data);
      setSections(sectionsRes.data);
      if (sectionsRes.data.length > 0) setActiveSection(sectionsRes.data[0]);

      if (audioRes.data?.id && audioRes.data.analysis_status === "done") {
        const analysisRes = await audioApi.getAnalysis(audioRes.data.id);
        setAnalysis(analysisRes.data);
      }

      try {
        const ffRes = await flowfitApi.getLatest(projectId);
        setFlowfitResult(ffRes.data);
      } catch {
        // no results yet — that's fine
      }
    } catch {
      router.push("/dashboard");
    } finally {
      setLoading(false);
    }
  }, [projectId, router]);

  useEffect(() => {
    if (!isLoggedIn()) { router.push("/login"); return; }
    loadAll();
  }, [loadAll, router]);

  // Poll audio analysis status if pending/processing
  useEffect(() => {
    if (!audio) return;
    if (audio.analysis_status === "done" || audio.analysis_status === "failed") return;
    const interval = setInterval(async () => {
      const res = await audioApi.get(projectId);
      setAudio(res.data);
      if (res.data?.analysis_status === "done" && res.data.id) {
        const aRes = await audioApi.getAnalysis(res.data.id);
        setAnalysis(aRes.data);
        clearInterval(interval);
      }
    }, 3000);
    return () => clearInterval(interval);
  }, [audio, projectId]);

  async function onAudioUploaded(newAudio: AudioFile) {
    setAudio(newAudio);
    setAnalysis(null);
  }

  async function onSectionGenerated(section: LyricSection) {
    setSections((prev) => [...prev, section]);
    setActiveSection(section);
  }

  async function onSectionUpdated(updated: LyricSection) {
    setSections((prev) => prev.map((s) => (s.id === updated.id ? updated : s)));
    if (activeSection?.id === updated.id) setActiveSection(updated);
  }

  async function runFlowFit(flowMode: string) {
    if (!activeSection) return;
    const res = await flowfitApi.analyze(projectId, activeSection.id, flowMode);
    setFlowfitResult(res.data);
  }

  async function runLyricAnalysis(sectionId: string) {
    const res = await lyricsApi.analyze(projectId, sectionId);
    setLyricAnalysis(res.data);
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center text-gray-500">
        Loading workspace…
      </div>
    );
  }

  if (!project) return null;

  const audioUrl = audio
    ? `${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}/storage/${audio.storage_url.split("/").pop()}`
    : null;

  return (
    <div className="min-h-screen flex flex-col bg-[#0F0F13]">
      {/* Top bar */}
      <header className="flex items-center gap-4 px-5 py-3 border-b border-[#2E2E3E]">
        <Link href="/dashboard" className="text-gray-500 hover:text-white text-sm transition-colors">
          ← Projects
        </Link>
        <h1 className="text-white font-semibold text-base truncate flex-1">{project.title}</h1>
        <div className="flex items-center gap-2 text-xs text-gray-500">
          {analysis?.bpm && <span className="px-2 py-1 rounded bg-[#22222E]">{formatBpm(analysis.bpm)}</span>}
          {analysis?.estimated_key && <span className="px-2 py-1 rounded bg-[#22222E]">{analysis.estimated_key}</span>}
          {audio?.duration_seconds && <span className="px-2 py-1 rounded bg-[#22222E]">{formatDuration(audio.duration_seconds)}</span>}
        </div>
        <Link href={`/projects/${projectId}/export`} className="btn-secondary text-xs">
          Export
        </Link>
        <button onClick={() => { removeToken(); router.push("/login"); }} className="btn-ghost text-xs">
          Log out
        </button>
      </header>

      {/* Waveform / Audio area */}
      <div className="border-b border-[#2E2E3E] px-5 py-4 bg-[#1A1A23]">
        {audio ? (
          <div className="flex flex-col gap-3">
            <div className="flex items-center justify-between">
              <span className="text-xs text-gray-500">{audio.original_filename}</span>
              <span className={`text-xs px-2 py-0.5 rounded-full ${
                audio.analysis_status === "done" ? "bg-green-900/40 text-green-400" :
                audio.analysis_status === "failed" ? "bg-red-900/40 text-red-400" :
                "bg-yellow-900/40 text-yellow-400"
              }`}>
                {audio.analysis_status}
              </span>
            </div>
            {audioUrl && <WaveformViewer url={audioUrl} />}
          </div>
        ) : (
          <AudioUploader projectId={projectId} onUploaded={onAudioUploaded} />
        )}
      </div>

      {/* Main 3-column layout */}
      <div className="flex flex-1 min-h-0 overflow-hidden">
        {/* Left panel */}
        <aside className="w-64 shrink-0 border-r border-[#2E2E3E] flex flex-col overflow-y-auto">
          <div className="flex border-b border-[#2E2E3E]">
            {(["settings", "structure"] as const).map((tab) => (
              <button
                key={tab}
                onClick={() => setLeftTab(tab)}
                className={`flex-1 py-2.5 text-xs font-medium capitalize transition-colors ${
                  leftTab === tab
                    ? "text-white border-b-2 border-brand"
                    : "text-gray-500 hover:text-gray-300"
                }`}
              >
                {tab}
              </button>
            ))}
          </div>
          <div className="flex-1 p-4 overflow-y-auto">
            {leftTab === "settings" && (
              <ProjectSettingsPanel
                project={project}
                onUpdated={setProject}
              />
            )}
            {leftTab === "structure" && (
              <div className="flex flex-col gap-2">
                <p className="label">Sections</p>
                {sections.length === 0 && (
                  <p className="text-xs text-gray-600">No sections yet.</p>
                )}
                {sections.map((s) => (
                  <button
                    key={s.id}
                    onClick={() => setActiveSection(s)}
                    className={`w-full text-left px-3 py-2 rounded-lg text-sm transition-colors ${
                      activeSection?.id === s.id
                        ? "bg-brand/20 text-brand-light border border-brand/30"
                        : "text-gray-400 hover:bg-[#22222E] hover:text-white"
                    }`}
                  >
                    <span className="block font-medium capitalize">{s.section_type}</span>
                    <span className="block text-xs text-gray-600 truncate">
                      {s.title || `${s.lyrics.length} bars`}
                    </span>
                  </button>
                ))}
              </div>
            )}
          </div>
        </aside>

        {/* Center: lyrics editor */}
        <main className="flex-1 flex flex-col overflow-y-auto">
          <LyricsEditor
            projectId={projectId}
            section={activeSection}
            lyricAnalysis={lyricAnalysis}
            onSectionUpdated={onSectionUpdated}
            onAnalyze={runLyricAnalysis}
          />
        </main>

        {/* Right panel */}
        <aside className="w-72 shrink-0 border-l border-[#2E2E3E] flex flex-col overflow-y-auto">
          <div className="p-4 border-b border-[#2E2E3E]">
            <AIActionsPanel
              projectId={projectId}
              activeSection={activeSection}
              analysis={analysis}
              onGenerated={onSectionGenerated}
            />
          </div>

          <div className="p-4 border-b border-[#2E2E3E]">
            {activeSection && (
              <div className="flex flex-col gap-2">
                <p className="label">FlowFit</p>
                <select
                  className="input text-xs"
                  id="flow-mode"
                  defaultValue="standard"
                  onChange={(e) => runFlowFit(e.target.value)}
                >
                  <option value="slow">Slow flow</option>
                  <option value="standard">Standard flow</option>
                  <option value="double_time">Double-time</option>
                </select>
                <button
                  className="btn-primary text-xs w-full"
                  onClick={() => {
                    const sel = document.getElementById("flow-mode") as HTMLSelectElement;
                    runFlowFit(sel.value);
                  }}
                >
                  Analyze FlowFit
                </button>
              </div>
            )}
            {flowfitResult && (
              <div className="mt-4">
                <FlowFitScoreCard result={flowfitResult} />
              </div>
            )}
          </div>

          {flowfitResult && (
            <div className="p-4 flex-1 overflow-y-auto">
              <FlowFeedbackPanel result={flowfitResult} />
            </div>
          )}

          {analysis && (
            <div className="p-4 border-t border-[#2E2E3E]">
              <AudioAnalysisPanel analysis={analysis} />
            </div>
          )}
        </aside>
      </div>
    </div>
  );
}
