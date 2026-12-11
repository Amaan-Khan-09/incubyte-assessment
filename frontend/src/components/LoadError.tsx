/** Shown in place of a list that could not be loaded. */

export function LoadError({ message, onRetry }: { message: string; onRetry: () => void }) {
  return (
    <div role="alert" className="mt-6 rounded-2xl border border-danger/50 bg-danger/10 p-6">
      <p className="text-danger">{message}</p>
      <button type="button" onClick={onRetry} className="mt-3 cursor-pointer font-semibold underline">
        Try again
      </button>
    </div>
  );
}
