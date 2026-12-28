/**
 * Page section wrapper with optional heading and description.
 */
export default function Section({ title, description, children, className }) {
  return (
    <section className={`mb-8 ${className || ""}`}>
      {title && (
        <div className="mb-4">
          <h2 className="text-xl font-bold text-text-main mb-1">{title}</h2>
          {description && (
            <p className="text-sm text-text-secondary">{description}</p>
          )}
        </div>
      )}
      <div className="space-y-4">{children}</div>
    </section>
  );
}
