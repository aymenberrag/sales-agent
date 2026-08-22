export default function Select({ label, className = "", children, ...props }) {
  return (
    <label className="block">
      {label && (
        <span className="block text-xs font-medium text-[var(--text-muted)] mb-1.5">{label}</span>
      )}
      <select
        className={`w-full rounded-lg border border-[var(--border)] bg-white px-3 py-2 text-sm outline-none transition-colors focus:border-[var(--accent-dark)] focus:ring-2 focus:ring-[var(--accent-soft)] ${className}`}
        {...props}
      >
        {children}
      </select>
    </label>
  );
}
