/**
 * Loading state with spinner and optional message.
 */
export default function LoadingState({ message = "Loading..." }) {
  return (
    <div className="flex flex-col items-center justify-center py-12 text-center">
      <div className="w-8 h-8 rounded-full border-4 border-teal-light border-t-teal-primary animate-spin mb-4"></div>
      <p className="text-text-secondary">{message}</p>
    </div>
  );
}
