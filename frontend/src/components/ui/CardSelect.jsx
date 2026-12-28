/**
 * Card-based multi-select for interests, abilities, etc.
 * Each option is a selectable card that toggles on click.
 */
export default function CardSelect({
  label,
  options,
  value,
  onChange,
  helper,
  error,
  cols = 2,
}) {
  const items = Array.isArray(value) ? value : [];
  const colClass = cols === 3 ? "grid-cols-1 sm:grid-cols-2 lg:grid-cols-3" : "grid-cols-1 sm:grid-cols-2";

  const toggle = (option) => {
    if (items.includes(option.key)) {
      onChange(items.filter((i) => i !== option.key));
    } else {
      onChange([...items, option.key]);
    }
  };

  return (
    <div className="space-y-2">
      <label className="block text-sm font-semibold text-text-main">{label}</label>
      {helper && <p className="text-xs text-text-secondary">{helper}</p>}
      <div className={`grid gap-3 ${colClass}`}>
        {options.map((option) => {
          const isSelected = items.includes(option.key);
          return (
            <button
              key={option.key}
              type="button"
              onClick={() => toggle(option)}
              className={`p-4 rounded-xl border transition-all duration-200 text-left ${
                isSelected
                  ? "bg-teal-primary border-teal-primary text-white shadow-sm"
                  : "bg-white border-border text-text-main hover:border-teal-accent hover:bg-teal-bg"
              }`}
            >
              <div className="font-semibold">{option.label || option}</div>
              {option.desc && (
                <p className="text-xs text-text-secondary mt-1">{option.desc}</p>
              )}
            </button>
          );
        })}
      </div>
      {error && <p className="text-sm text-red-600">{error}</p>}
    </div>
  );
}
