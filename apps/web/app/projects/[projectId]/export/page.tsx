"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { projectsApi, exportApi } from "@/lib/api";
import { isLoggedIn } from "@/lib/auth";
import type { Project } from "@/types/project";

export default function ExportPage() {
  const params = useParams();
  const router = useRouter();
  const projectId = params.projectId as string;

  const [project, setProject] = useState<Project | null>(null);
  const [format, setFormat] = useState<"txt" | "json">("txt");
  const [content, setContent] = useState<string>("");
  const [loading, setLoading] = useState(false);
  const [generated, setGenerated] = useState(false);

  useEffect(() => {
    if (!isLoggedIn()) { router.push("/login"); return; }
    projectsApi.get(projectId).then((r) => setProject(r.data));
  }, [projectId, router]);

  async function generate() {
    setLoading(true);
    try {
      const res = await exportApi.export(projectId, format);
      setContent(res.data.content);
      setGenerated(true);
    } finally {
      setLoading(false);
    }
  }

  function download() {
    const blob = new Blob([content], { type: "text/plain" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${project?.title || "verselab"}.${format}`;
    a.click();
    URL.revokeObjectURL(url);
  }

  return (
    <div className="min-h-screen flex flex-col">
      <header className="flex items-center gap-4 px-6 py-4 border-b border-[#2E2E3E]">
        <Link href={`/projects/${projectId}`} className="text-gray-500 hover:text-white text-sm">
          ← Back to workspace
        </Link>
        <h1 className="text-white font-semibold flex-1">
          Export — {project?.title || "…"}
        </h1>
      </header>

      <main className="flex-1 px-6 py-8 max-w-3xl mx-auto w-full">
        <div className="card p-6 mb-6">
          <p className="label">Export format</p>
          <div className="flex gap-3 mt-2">
            {(["txt", "json"] as const).map((f) => (
              <button
                key={f}
                onClick={() => { setFormat(f); setGenerated(false); }}
                className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                  format === f
                    ? "bg-brand text-white"
                    : "bg-[#22222E] text-gray-400 hover:text-white"
                }`}
              >
                .{f.toUpperCase()}
              </button>
            ))}
          </div>
          <p className="text-xs text-gray-500 mt-3">
            {format === "txt"
              ? "Plain text song sheet — ready to paste into your notes or print."
              : "JSON export with full project structure, lyrics, and metadata."}
          </p>

          <button
            className="btn-primary mt-5 w-full"
            onClick={generate}
            disabled={loading}
          >
            {loading ? "Generating…" : "Generate export"}
          </button>
        </div>

        {generated && (
          <div className="card p-6">
            <div className="flex items-center justify-between mb-4">
              <p className="font-medium text-white">Preview</p>
              <button className="btn-primary text-sm" onClick={download}>
                Download .{format}
              </button>
            </div>
            <pre className="text-xs text-gray-300 whitespace-pre-wrap bg-[#0F0F13] rounded-lg p-4 max-h-[500px] overflow-y-auto font-mono">
              {content}
            </pre>
          </div>
        )}

        <p className="text-xs text-gray-600 mt-6 text-center">
          AI assistance was used for lyric suggestions, structure suggestions, and performance notes.
          Final creative decisions belong to you.
        </p>
      </main>
    </div>
  );
}
