/**
 * Reusable Button component with teal design system.
 * Variants: primary (solid teal), secondary (outline), ghost (text only)
 */
export default function Button({
  children,
  variant = "primary",
  disabled = false,
  loading = false,
  className = "",
  onClick,
  type = "button",
  ...props
}) {
  const base =
    "inline-flex items-center justify-center gap-2 rounded-xl font-medium transition-all duration-200 disabled:opacity-50 disabled:pointer-events-none";
  const variants = {
    primary:
      "bg-teal-primary text-white shadow-sm hover:bg-teal-accent focus:outline-none focus:ring-2 focus:ring-teal-accent focus:ring-offset-1",
    secondary:
      "border border-border bg-white text-teal-primary hover:bg-teal-bg focus:outline-none focus:ring-2 focus:ring-teal-accent focus:ring-offset-1",
    ghost:
      "bg-transparent text-text-secondary hover:bg-teal-bg focus:outline-none focus:ring-2 focus:ring-teal-accent focus:ring-offset-1",
  };

  return (
    <button
      type={type}
      disabled={disabled || loading}
      onClick={onClick}
      className={`${base} ${variants[variant]} ${className}`}
      {...props}
    >
      {loading && (
        <svg
          className="w-4 h-4 animate-spin"
          xmlns="http://www.w3.org/2000/svg"
          fill="none"
          viewBox="0 0 24 24"
        >
          <circle
            className="opacity-25"
            cx="12"
            cy="12"
            r="10"
            stroke="currentColor"
            strokeWidth="4"
          ></circle>
          <path
            className="opacity-75"
            fill="currentColor"
            d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
          ></path>
        </svg>
      )}
      {children}
    </button>
  );
}
