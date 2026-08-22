const STATUS_STYLES = {
  pending: "bg-[var(--info-soft)] text-[var(--info)]",
  confirmed: "bg-[var(--accent-soft)] text-[var(--accent-dark)]",
  processing: "bg-[var(--accent-soft)] text-[var(--accent-dark)]",
  shipped: "bg-[var(--info-soft)] text-[var(--info)]",
  delivered: "bg-[var(--success-soft)] text-[var(--success)]",
  cancelled: "bg-[var(--danger-soft)] text-[var(--danger)]",
  in_stock: "bg-[var(--success-soft)] text-[var(--success)]",
  low_stock: "bg-[var(--accent-soft)] text-[var(--accent-dark)]",
  out_of_stock: "bg-[var(--danger-soft)] text-[var(--danger)]",
};

export default function Badge({ status, children }) {
  const style = STATUS_STYLES[status] || "bg-gray-100 text-gray-600";
  return (
    <span
      className={`tag-notch inline-flex items-center px-2.5 py-1 pr-4 text-xs font-semibold uppercase tracking-wide ${style}`}
    >
      {children || status}
    </span>
  );
}
