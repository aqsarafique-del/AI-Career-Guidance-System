/**
 * Form input with label, helper text, and error state.
 */
import { useState } from 'react';

export default function Input({
  id,
  label,
  type = "text",
  value,
  onChange,
  placeholder,
  error,
  helper,
  required,
  className,
}) {
  const [focused, setFocused] = useState(false);
  const hasError = !!error;
  const inputClass = `
    w-full px-4 py-3 rounded-xl border transition-all duration-200
    focus:outline-none focus:ring-2 focus:ring-offset-1
    ${hasError
      ? "border-red-500 focus:ring-red-500"
      : focused
      ? "border-teal-primary focus:ring-teal-accent"
      : "border-border"}
    text-text-main bg-white
  `;

  return (
    <div className={`space-y-2 ${className || ""}`}>
      <label
        htmlFor={id}
        className="block text-sm font-semibold text-text-main"
      >
        {label} {required && <span className="text-red-500">*</span>}
      </label>
      <input
        id={id}
        type={type}
        value={value || ""}
        onChange={onChange}
        onFocus={() => setFocused(true)}
        onBlur={() => setFocused(false)}
        placeholder={placeholder}
        required={required}
        className={inputClass}
      />
      {error && (
        <p className="text-sm text-red-600">{error}</p>
      )}
      {!error && helper && <p className="text-sm text-text-secondary">{helper}</p>}
    </div>
  );
}
