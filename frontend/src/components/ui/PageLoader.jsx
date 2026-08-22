import Spinner from "./Spinner";

export default function PageLoader() {
  return (
    <div className="flex items-center justify-center py-24 text-[var(--text-muted)]">
      <Spinner size={28} />
    </div>
  );
}
