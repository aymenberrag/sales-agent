export default function Button({
  variant = "primary",
  size = "md",
  className = "",
  children,
  ...props
}) {
  const base =
    "inline-flex items-center justify-center gap-2 font-medium rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed focus:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-[var(--accent)]";
  const sizes = {
    sm: "px-3 py-1.5 text-sm",
    md: "px-4 py-2 text-sm",
    lg: "px-5 py-2.5 text-base",
  };
  const variants = {
    primary: "bg-[var(--ink)] text-white hover:bg-[var(--ink-soft)]",
    accent: "bg-[var(--accent)] text-[var(--ink)] hover:bg-[var(--accent-dark)] hover:text-white",
    outline: "border border-[var(--border)] text-[var(--text)] hover:bg-[var(--paper)]",
    ghost: "text-[var(--text-muted)] hover:bg-[var(--paper)] hover:text-[var(--text)]",
    danger: "bg-[var(--danger)] text-white hover:opacity-90",
  };

  return (
    <button className={`${base} ${sizes[size]} ${variants[variant]} ${className}`} {...props}>
      {children}
    </button>
  );
}
