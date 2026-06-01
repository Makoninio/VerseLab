import type { FlowFitResult, BarScore } from "@/types/flowfit";
import { DENSITY_COLORS } from "@/lib/constants";
import { scoreColor } from "@/lib/formatters";

interface Props {
  result: FlowFitResult;
}

export default function FlowFeedbackPanel({ result }: Props) {
  return (
    <div className="flex flex-col gap-4">
      {/* Global feedback */}
      {result.global_feedback.length > 0 && (
        <div>
          <p className="label mb-2">Feedback</p>
          <ul className="flex flex-col gap-2">
            {result.global_feedback.map((f, i) => (
              <li key={i} className="text-xs text-gray-400 flex items-start gap-2">
                <span className="text-brand mt-0.5 shrink-0">→</span>
                {f}
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Bar scores */}
      {result.bar_scores.length > 0 && (
        <div>
          <p className="label mb-2">Bar breakdown</p>
          <div className="flex flex-col gap-1">
            {result.bar_scores.map((bar: BarScore) => (
              <div key={bar.bar_number} className="bg-[#22222E] rounded-lg p-2.5 text-xs">
                <div className="flex items-center justify-between mb-1">
                  <span className="text-gray-500 font-mono">Bar {bar.bar_number}</span>
                  <span className={`font-semibold ${scoreColor(bar.score)}`}>
                    {Math.round(bar.score)}
                  </span>
                </div>
                <div className="flex items-center gap-2 text-gray-600">
                  <span className={DENSITY_COLORS[bar.density] || "text-gray-400"}>
                    {bar.density}
                  </span>
                  <span>·</span>
                  <span>{bar.syllable_count} syl.</span>
                </div>
                {bar.issue && (
                  <p className="text-orange-400 mt-1">{bar.issue}</p>
                )}
                <p className="text-gray-500 mt-0.5 leading-relaxed">{bar.suggestion}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
