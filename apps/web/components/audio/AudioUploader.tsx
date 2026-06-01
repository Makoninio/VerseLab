"use client";

import { useRef, useState } from "react";
import { audioApi } from "@/lib/api";
import type { AudioFile } from "@/types/audio";

interface Props {
  projectId: string;
  onUploaded: (audio: AudioFile) => void;
}

export default function AudioUploader({ projectId, onUploaded }: Props) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const [dragging, setDragging] = useState(false);

  async function handleFile(file: File) {
    setError("");
    const allowed = ["audio/mpeg", "audio/wav", "audio/x-wav", "audio/mp4", "audio/x-m4a", "audio/flac", "audio/x-flac"];
    if (!allowed.includes(file.type) && !file.name.match(/\.(mp3|wav|m4a|flac)$/i)) {
      setError("Unsupported file type. Use MP3, WAV, M4A, or FLAC.");
      return;
    }
    if (file.size > 50 * 1024 * 1024) {
      setError("File is too large. Maximum size is 50 MB.");
      return;
    }
    setUploading(true);
    try {
      const res = await audioApi.upload(projectId, file);
      onUploaded(res.data);
    } catch {
      setError("Upload failed. Please try again.");
    } finally {
      setUploading(false);
    }
  }

  return (
    <div
      className={`border-2 border-dashed rounded-xl p-8 text-center transition-colors cursor-pointer ${
        dragging
          ? "border-brand bg-brand/5"
          : "border-[#2E2E3E] hover:border-gray-500"
      }`}
      onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
      onDragLeave={() => setDragging(false)}
      onDrop={(e) => {
        e.preventDefault();
        setDragging(false);
        const file = e.dataTransfer.files[0];
        if (file) handleFile(file);
      }}
      onClick={() => inputRef.current?.click()}
    >
      <input
        ref={inputRef}
        type="file"
        className="hidden"
        accept=".mp3,.wav,.m4a,.flac,audio/*"
        onChange={(e) => { const f = e.target.files?.[0]; if (f) handleFile(f); }}
      />
      <div className="text-3xl mb-3">🎵</div>
      {uploading ? (
        <p className="text-gray-400">Uploading and analyzing beat…</p>
      ) : (
        <>
          <p className="text-gray-300 font-medium mb-1">Drop your beat here</p>
          <p className="text-xs text-gray-600">MP3, WAV, M4A, or FLAC — up to 50 MB</p>
        </>
      )}
      {error && <p className="text-red-400 text-sm mt-3">{error}</p>}
    </div>
  );
}
