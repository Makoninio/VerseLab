"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { projectsApi, authApi } from "@/lib/api";
import { removeToken, isLoggedIn } from "@/lib/auth";
import type { Project } from "@/types/project";
import { formatDate, formatBpm } from "@/lib/formatters";

export default function DashboardPage() {
  const router = useRouter();
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(true);
  const [showCreate, setShowCreate] = useState(false);
  const [newTitle, setNewTitle] = useState("");
  const [creating, setCreating] = useState(false);

  useEffect(() => {
    if (!isLoggedIn()) { router.push("/login"); return; }
    loadProjects();
  }, [router]);

  async function loadProjects() {
    try {
      const res = await projectsApi.list();
      setProjects(res.data);
    } finally {
      setLoading(false);
    }
  }

  async function createProject() {
    if (!newTitle.trim()) return;
    setCreating(true);
    try {
      const res = await projectsApi.create({ title: newTitle.trim() });
      router.push(`/projects/${res.data.id}`);
    } finally {
      setCreating(false);
    }
  }

  async function deleteProject(id: string, e: React.MouseEvent) {
    e.preventDefault();
    e.stopPropagation();
    if (!confirm("Delete this project?")) return;
    await projectsApi.delete(id);
    setProjects((p) => p.filter((x) => x.id !== id));
  }

  function handleLogout() {
    removeToken();
    router.push("/login");
  }

  return (
    <div className="min-h-screen flex flex-col">
      {/* Navbar */}
      <nav className="flex items-center justify-between px-6 py-4 border-b border-[#2E2E3E]">
        <Link href="/" className="text-lg font-bold">
          Verse<span className="text-brand">Lab</span>
        </Link>
        <button onClick={handleLogout} className="btn-ghost text-sm">
          Log out
        </button>
      </nav>

      <main className="flex-1 px-6 py-8 max-w-5xl mx-auto w-full">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-2xl font-bold text-white">Your Projects</h1>
            <p className="text-gray-500 text-sm mt-1">
              {projects.length} project{projects.length !== 1 ? "s" : ""}
            </p>
          </div>
          <button className="btn-primary" onClick={() => setShowCreate(true)}>
            + New project
          </button>
        </div>

        {/* Create modal */}
        {showCreate && (
          <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50 px-4">
            <div className="card p-6 w-full max-w-md">
              <h2 className="font-semibold text-white mb-4">New project</h2>
              <input
                className="input mb-4"
                placeholder="Project title…"
                value={newTitle}
                onChange={(e) => setNewTitle(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && createProject()}
                autoFocus
              />
              <div className="flex gap-3 justify-end">
                <button
                  className="btn-secondary"
                  onClick={() => { setShowCreate(false); setNewTitle(""); }}
                >
                  Cancel
                </button>
                <button className="btn-primary" onClick={createProject} disabled={creating}>
                  {creating ? "Creating…" : "Create"}
                </button>
              </div>
            </div>
          </div>
        )}

        {loading ? (
          <div className="text-center text-gray-500 py-20">Loading projects…</div>
        ) : projects.length === 0 ? (
          <div className="text-center py-20">
            <p className="text-gray-400 mb-4">No projects yet.</p>
            <button className="btn-primary" onClick={() => setShowCreate(true)}>
              Create your first project
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {projects.map((p) => (
              <Link key={p.id} href={`/projects/${p.id}`}>
                <div className="card p-5 hover:border-brand/40 transition-colors cursor-pointer group">
                  <div className="flex items-start justify-between mb-3">
                    <h3 className="font-semibold text-white group-hover:text-brand-light transition-colors line-clamp-1">
                      {p.title}
                    </h3>
                    <button
                      onClick={(e) => deleteProject(p.id, e)}
                      className="text-gray-600 hover:text-red-400 transition-colors text-xs ml-2 shrink-0"
                    >
                      ✕
                    </button>
                  </div>
                  <div className="flex flex-wrap gap-2 mb-3">
                    {p.genre && (
                      <span className="text-xs px-2 py-0.5 rounded-full bg-brand/10 text-brand-light border border-brand/20">
                        {p.genre}
                      </span>
                    )}
                    {p.bpm && (
                      <span className="text-xs px-2 py-0.5 rounded-full bg-[#22222E] text-gray-400">
                        {formatBpm(p.bpm)}
                      </span>
                    )}
                  </div>
                  <p className="text-xs text-gray-600">
                    Updated {formatDate(p.updated_at)}
                  </p>
                </div>
              </Link>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
