import type { AudioAnalysis } from "@/types/audio";
import { formatBpm, formatDuration } from "@/lib/formatters";

interface Props {
  analysis: AudioAnalysis;
}

export default function AudioAnalysisPanel({ analysis }: Props) {
  const sections = analysis.suggested_sections || [];

  return (
    <div className="flex flex-col gap-3">
      <p className="label">Beat Analysis</p>
      <div className="grid grid-cols-2 gap-2">
        {[
          { label: "BPM", value: formatBpm(analysis.bpm) },
          { label: "Key", value: analysis.estimated_key || "—" },
        ].map((item) => (
          <div key={item.label} className="bg-[#22222E] rounded-lg p-2.5 text-center">
            <p className="text-xs text-gray-500">{item.label}</p>
            <p className="text-sm font-semibold text-white mt-0.5">{item.value}</p>
          </div>
        ))}
      </div>

      {sections.length > 0 && (
        <div>
          <p className="text-xs text-gray-500 mb-2">Detected sections</p>
          <div className="flex flex-col gap-1">
            {sections.map((s, i) => (
              <div key={i} className="flex items-center justify-between text-xs text-gray-400">
                <span className="capitalize text-gray-300">{s.label}</span>
                <span className="font-mono text-gray-600">
                  {s.start.toFixed(0)}s – {s.end.toFixed(0)}s
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
