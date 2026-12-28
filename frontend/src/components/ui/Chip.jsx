/**
 * Removable chip/tag for selected items (skills, interests, subjects, etc.).
 */
export default function Chip({ label, onRemove, selected = false, className }) {
  const base =
    "inline-flex items-center gap-2 px-3 py-1.5 rounded-full text-sm font-medium border transition-colors";
  const styles = selected
    ? "bg-teal-primary border-teal-primary text-white"
    : "bg-teal-bg border-border text-text-main hover:bg-teal-light";

  return (
    <span
      className={`${base} ${styles} ${className || ""}`}
    >
      {label}
      {onRemove && (
        <button
          onClick={(e) => {
            e.stopPropagation();
            onRemove();
          }}
          className="w-4 h-4 flex items-center justify-center rounded-full hover:bg-red-100 text-red-500"
          aria-label={`Remove ${label}`}
        >
          <svg className="w-2 h-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      )}
    </span>
  );
}
