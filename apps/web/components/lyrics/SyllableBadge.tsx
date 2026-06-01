interface Props {
  count: number;
  colorClass: string;
}

export default function SyllableBadge({ count, colorClass }: Props) {
  return (
    <span
      className={`mt-2 text-xs font-mono shrink-0 px-1.5 py-0.5 rounded bg-[#22222E] ${colorClass}`}
      title="Estimated syllables"
    >
      {count}
    </span>
  );
}
