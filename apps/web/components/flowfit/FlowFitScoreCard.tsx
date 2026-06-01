import type { FlowFitResult } from "@/types/flowfit";
import { scoreColor } from "@/lib/formatters";

interface Props {
  result: FlowFitResult;
}

export default function FlowFitScoreCard({ result }: Props) {
  const score = Math.round(result.overall_score);
  const circumference = 2 * Math.PI * 30;
  const offset = circumference - (score / 100) * circumference;

  return (
    <div className="flex flex-col items-center gap-2">
      <p className="label w-full">FlowFit Score</p>
      <div className="relative flex items-center justify-center">
        <svg width="80" height="80" className="-rotate-90">
          <circle cx="40" cy="40" r="30" fill="none" stroke="#2E2E3E" strokeWidth="6" />
          <circle
            cx="40"
            cy="40"
            r="30"
            fill="none"
            strokeWidth="6"
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            strokeLinecap="round"
            className={`transition-all duration-700 ${
              score >= 80 ? "stroke-green-400"
              : score >= 65 ? "stroke-yellow-400"
              : score >= 50 ? "stroke-orange-400"
              : "stroke-red-400"
            }`}
          />
        </svg>
        <span className={`absolute text-xl font-bold ${scoreColor(score)}`}>{score}</span>
      </div>
      <p className="text-xs text-gray-500">
        {score >= 80 ? "Great fit" : score >= 65 ? "Good fit" : score >= 50 ? "Needs work" : "Poor fit"}
      </p>
    </div>
  );
}
