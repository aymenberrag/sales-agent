import Modal from "./Modal";
import Button from "./Button";

export default function ConfirmDialog({ open, onClose, onConfirm, title, message, danger = true, confirmLabel = "Confirm" }) {
  return (
    <Modal open={open} onClose={onClose} title={title} maxWidth="max-w-sm" footer={
      <>
        <Button variant="ghost" onClick={onClose}>Cancel</Button>
        <Button variant={danger ? "danger" : "accent"} onClick={onConfirm}>{confirmLabel}</Button>
      </>
    }>
      <p className="text-sm text-[var(--text-muted)]">{message}</p>
    </Modal>
  );
}
