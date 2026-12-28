/**
 * Step progress indicator for multi-step forms.
 */
export default function StepProgress({ currentStep, totalSteps, labels }) {
  return (
    <div className="space-y-4">
      <div className="flex justify-between text-xs font-semibold text-text-secondary mb-2">
        {labels.map((label, i) => (
          <span
            key={label}
            className={`text-center ${
              i < currentStep
                ? "text-teal-primary"
                : i === currentStep
                ? "text-teal-primary font-bold"
                : "text-text-secondary"
            }`}
          >
            {label}
          </span>
        ))}
      </div>
      <div className="w-full bg-border h-1 rounded-full overflow-hidden">
        <div
          className="h-full bg-teal-primary transition-all duration-300"
          style={{ width: `${((currentStep + 1) / totalSteps) * 100}%` }}
        />
      </div>
      <div className="flex justify-between text-xs text-text-secondary">
        {labels.map((_, i) => (
          <span key={i} className="w-1/6 text-center">
            {i + 1}
          </span>
        ))}
      </div>
    </div>
  );
}
