export function ErrorNote({ children }: { children: string }) {
  return (
    <p role="alert" className="rounded-lg border border-danger/50 bg-danger/10 px-4 py-3 text-sm text-danger">
      {children}
    </p>
  );
}
