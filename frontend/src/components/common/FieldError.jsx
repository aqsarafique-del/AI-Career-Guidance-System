/**
 * Shows a single field-level error message below an input.
 */
export default function FieldError({ message }) {
  if (!message) return null
  return <p className="text-red-600 text-sm mt-1 mb-2">{message}</p>
}
