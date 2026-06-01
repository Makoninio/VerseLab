export interface AudioFile {
  id: string;
  project_id: string;
  storage_url: string;
  original_filename: string | null;
  duration_seconds: number | null;
  mime_type: string | null;
  analysis_status: "pending" | "processing" | "done" | "failed";
  created_at: string;
}

export interface EnergyPoint {
  time: number;
  energy: number;
}

export interface SuggestedSection {
  label: string;
  start: number;
  end: number;
}

export interface AudioAnalysis {
  id: string;
  audio_id: string;
  bpm: number | null;
  estimated_key: string | null;
  beat_timestamps: number[] | null;
  downbeat_estimates: number[] | null;
  energy_curve: EnergyPoint[] | null;
  suggested_sections: SuggestedSection[] | null;
  created_at: string;
}
