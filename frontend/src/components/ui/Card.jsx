export default function Card({ className = "", children, ...props }) {
  return (
    <div
      className={`bg-[var(--card)] border border-[var(--border)] rounded-2xl ${className}`}
      {...props}
    >
      {children}
    </div>
  );
}
