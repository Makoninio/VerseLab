"use client";

import { useEffect, useRef } from "react";

interface Props {
  url: string;
}

export default function WaveformViewer({ url }: Props) {
  const containerRef = useRef<HTMLDivElement>(null);
  const wavesurferRef = useRef<unknown>(null);

  useEffect(() => {
    if (!containerRef.current) return;

    let ws: { destroy: () => void; on: (event: string, cb: unknown) => void } | null = null;

    async function init() {
      const WaveSurfer = (await import("wavesurfer.js")).default;
      if (!containerRef.current) return;

      if (wavesurferRef.current) {
        (wavesurferRef.current as { destroy: () => void }).destroy();
      }

      ws = WaveSurfer.create({
        container: containerRef.current,
        waveColor: "#4B4B6E",
        progressColor: "#7C3AED",
        cursorColor: "#A78BFA",
        barWidth: 2,
        barGap: 1,
        height: 72,
        normalize: true,
        interact: true,
      });

      wavesurferRef.current = ws;
      ws.load(url);
    }

    init();

    return () => {
      if (ws) ws.destroy();
    };
  }, [url]);

  return (
    <div className="w-full">
      <div ref={containerRef} className="w-full" />
      <p className="text-xs text-gray-600 mt-1">Click waveform to seek</p>
    </div>
  );
}
