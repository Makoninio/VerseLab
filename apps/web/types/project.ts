export interface Project {
  id: string;
  user_id: string;
  title: string;
  genre: string | null;
  subgenre: string | null;
  mood: string[] | null;
  bpm: number | null;
  musical_key: string | null;
  created_at: string;
  updated_at: string;
}

export interface ProjectCreate {
  title: string;
  genre?: string;
  subgenre?: string;
  mood?: string[];
  bpm?: number;
  musical_key?: string;
}

export interface ProjectUpdate extends Partial<ProjectCreate> {}
