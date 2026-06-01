export interface BarScore {
  bar_number: number;
  score: number;
  syllable_count: number;
  density: "sparse" | "light" | "medium" | "medium-high" | "heavy" | "crowded";
  issue: string | null;
  suggestion: string;
}

export interface FlowFitResult {
  id: string;
  project_id: string;
  lyric_section_id: string;
  overall_score: number;
  bar_scores: BarScore[];
  global_feedback: string[];
  created_at: string;
}

export type FlowMode = "slow" | "standard" | "double_time";
