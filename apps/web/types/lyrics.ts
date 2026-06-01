export interface LyricLine {
  bar_number: number;
  text: string;
  syllable_count?: number;
  rhyme_group?: string;
}

export interface LyricSection {
  id: string;
  project_id: string;
  section_type: "verse" | "hook" | "bridge" | "adlib" | "intro" | "outro";
  title: string | null;
  position: number;
  lyrics: LyricLine[];
  ai_generated: boolean;
  notes: string[] | null;
  performance_suggestions: string[] | null;
  created_at: string;
  updated_at: string;
}

export interface LyricAnalysis {
  id: string;
  lyric_section_id: string;
  syllable_counts: Array<{
    bar_number: number;
    line: string;
    estimated_syllables: number;
    confidence: number;
  }> | null;
  rhyme_groups: {
    rhyme_groups: Record<string, string[]>;
    bar_rhyme_groups: Record<string, string>;
    rhyme_density: number;
    internal_rhymes: Array<{
      bar_number: number;
      words: string[];
      rhyme_group: string;
    }>;
  } | null;
  rhyme_density: number | null;
  readability_score: number | null;
  created_at: string;
}

export type SectionType = "verse" | "hook" | "bridge" | "adlib" | "intro" | "outro";
