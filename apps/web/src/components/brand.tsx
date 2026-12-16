export function Wordmark({ compact = false }: { compact?: boolean }) {
  return (
    <strong className="rw-brand" data-compact={compact}>
      Roadwatch <span>Ghana</span>
    </strong>
  );
}
