/**
 * Match score badge with color based on score value.
 */
export default function Badge({ label, score, className }) {
  let colorClass = "bg-teal-light text-teal-primary border-teal-accent";
  if (score !== undefined) {
    const pct = Math.round(score * 100);
    if (pct >= 70) {
      colorClass = "bg-teal-light text-teal-primary border-teal-accent";
    } else if (pct >= 40) {
      colorClass = "bg-amber-50 text-amber-800 border-amber-200";
    } else {
      colorClass = "bg-red-50 text-red-800 border-red-200";
    }
  }

  const base =
    "inline-flex items-center gap-2 px-3 py-1.5 rounded-full text-sm font-semibold border";
  return (
    <span className={`${base} ${colorClass} ${className || ""}`}>
      {label}
      {score !== undefined && (
        <span className="w-2 h-2 rounded-full bg-current"></span>
      )}
    </span>
  );
}
