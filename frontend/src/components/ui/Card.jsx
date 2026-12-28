/**
 * White card with restrained shadow and rounded corners.
 */
export default function Card({ children, className, padded = true }) {
  return (
    <div
      className={`bg-white rounded-2xl border border-border shadow-sm ${padded ? "p-6" : ""} ${className || ""}`}
    >
      {children}
    </div>
  );
}
