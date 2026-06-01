export const GENRES = [
  "trap",
  "drill",
  "boom bap",
  "melodic rap",
  "R&B",
  "Afrobeats",
  "dancehall",
  "gospel",
  "pop",
  "lo-fi hip-hop",
  "conscious hip-hop",
  "cloud rap",
];

export const MOODS = [
  "dark",
  "reflective",
  "confident",
  "aggressive",
  "emotional",
  "late-night",
  "celebratory",
  "melancholic",
  "spiritual",
  "energetic",
  "chill",
  "romantic",
];

export const SECTION_TYPES = [
  { value: "verse", label: "Verse" },
  { value: "hook", label: "Hook / Chorus" },
  { value: "bridge", label: "Bridge" },
  { value: "adlib", label: "Ad-lib" },
  { value: "intro", label: "Intro" },
  { value: "outro", label: "Outro" },
];

export const FLOW_MODES = [
  { value: "slow", label: "Slow (6–10 syllables/bar)" },
  { value: "standard", label: "Standard (10–14 syllables/bar)" },
  { value: "double_time", label: "Double-time (14–22 syllables/bar)" },
];

export const DENSITY_COLORS: Record<string, string> = {
  sparse: "text-blue-400",
  light: "text-green-400",
  medium: "text-green-400",
  "medium-high": "text-yellow-400",
  heavy: "text-orange-400",
  crowded: "text-red-400",
};
