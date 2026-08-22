import { useEffect, useState } from "react";
import { Users, Plus, X } from "lucide-react";
import * as api from "../services/api";
import Card from "../components/ui/Card";
import Button from "../components/ui/Button";
import Input from "../components/ui/Input";
import Modal from "../components/ui/Modal";
import Badge from "../components/ui/Badge";
import PageLoader from "../components/ui/PageLoader";
import EmptyState from "../components/ui/EmptyState";
import { useToast } from "../context/ToastContext";
import { useAuth } from "../context/AuthContext";

export default function Customers() {
  const toast = useToast();
  const { store } = useAuth();
  const [customers, setCustomers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [modal, setModal] = useState(false);
  const [form, setForm] = useState({ name: "", phone: "", email: "" });
  const [detail, setDetail] = useState(null);
  const [detailLoading, setDetailLoading] = useState(false);

  const load = () => {
    setLoading(true);
    api
      .getCustomers()
      .then((res) => setCustomers(res.data))
      .catch(() => toast.error("Could not load customers."))
      .finally(() => setLoading(false));
  };

  useEffect(load, []);

  const handleCreate = async () => {
    if (!form.name.trim()) {
      toast.error("Name is required.");
      return;
    }
    try {
      await api.createCustomer(form);
      toast.success("Customer added.");
      setModal(false);
      setForm({ name: "", phone: "", email: "" });
      load();
    } catch (err) {
      toast.error(err.response?.data?.error || "Failed to add customer.");
    }
  };

  const openDetail = async (customer) => {
    setDetailLoading(true);
    setDetail({ id: customer.id });
    try {
      const res = await api.getCustomer(customer.id);
      setDetail(res.data);
    } catch {
      toast.error("Could not load customer details.");
      setDetail(null);
    } finally {
      setDetailLoading(false);
    }
  };

  if (loading) return <PageLoader />;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-display font-semibold text-2xl">Customers</h1>
          <p className="text-sm text-[var(--text-muted)]">{customers.length} customers</p>
        </div>
        <Button variant="accent" onClick={() => setModal(true)}>
          <Plus size={16} /> Add customer
        </Button>
      </div>

      {customers.length === 0 ? (
        <Card>
          <EmptyState
            icon={Users}
            title="No customers yet"
            description="Customers created manually or through AI conversations will appear here."
            action={<Button variant="accent" onClick={() => setModal(true)}><Plus size={16} /> Add customer</Button>}
          />
        </Card>
      ) : (
        <Card className="overflow-hidden">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-[var(--border)] text-left text-xs text-[var(--text-muted)] uppercase tracking-wide">
                <th className="px-5 py-3 font-medium">Name</th>
                <th className="px-5 py-3 font-medium">Phone</th>
                <th className="px-5 py-3 font-medium">Orders</th>
                <th className="px-5 py-3 font-medium">Total spent</th>
                <th className="px-5 py-3 font-medium">Last order</th>
              </tr>
            </thead>
            <tbody>
              {customers.map((c) => (
                <tr
                  key={c.id}
                  className="border-b border-[var(--border)] last:border-0 hover:bg-[var(--paper)]/50 cursor-pointer"
                  onClick={() => openDetail(c)}
                >
                  <td className="px-5 py-3 font-medium">{c.name}</td>
                  <td className="px-5 py-3 text-[var(--text-muted)]">{c.phone || "—"}</td>
                  <td className="px-5 py-3">{c.order_count}</td>
                  <td className="px-5 py-3 font-mono">{c.total_spent.toLocaleString()} {store?.currency}</td>
                  <td className="px-5 py-3 text-[var(--text-muted)] text-xs">
                    {c.last_order_at ? new Date(c.last_order_at).toLocaleDateString() : "—"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      )}

      <Modal
        open={modal}
        onClose={() => setModal(false)}
        title="Add customer"
        maxWidth="max-w-sm"
        footer={
          <>
            <Button variant="ghost" onClick={() => setModal(false)}>Cancel</Button>
            <Button variant="accent" onClick={handleCreate}>Save</Button>
          </>
        }
      >
        <div className="space-y-3">
          <Input label="Name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
          <Input label="Phone" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} />
          <Input label="Email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
        </div>
      </Modal>

      <Modal open={!!detail} onClose={() => setDetail(null)} title={detail?.name || "Customer"} maxWidth="max-w-lg">
        {detailLoading ? (
          <PageLoader />
        ) : detail ? (
          <div className="space-y-5">
            <div className="grid grid-cols-2 gap-3 text-sm">
              <div><span className="text-[var(--text-muted)]">Phone:</span> {detail.phone || "—"}</div>
              <div><span className="text-[var(--text-muted)]">Email:</span> {detail.email || "—"}</div>
              <div><span className="text-[var(--text-muted)]">Orders:</span> {detail.order_count}</div>
              <div><span className="text-[var(--text-muted)]">Total spent:</span> {detail.total_spent?.toLocaleString()} {store?.currency}</div>
            </div>

            <div>
              <h4 className="text-xs font-semibold uppercase tracking-wide text-[var(--text-muted)] mb-2">Orders</h4>
              {detail.orders?.length ? (
                <ul className="space-y-1.5">
                  {detail.orders.map((o) => (
                    <li key={o.id} className="flex items-center justify-between text-sm">
                      <span>#{o.id}</span>
                      <span className="font-mono">{o.total_amount.toLocaleString()} {store?.currency}</span>
                      <Badge status={o.status} />
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-sm text-[var(--text-muted)]">No orders yet.</p>
              )}
            </div>

            <div>
              <h4 className="text-xs font-semibold uppercase tracking-wide text-[var(--text-muted)] mb-2">Conversation history</h4>
              {detail.conversations?.length ? (
                <ul className="space-y-1.5">
                  {detail.conversations.map((c) => (
                    <li key={c.id} className="text-sm text-[var(--text-muted)] truncate">
                      {c.last_message || "(no messages)"}
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-sm text-[var(--text-muted)]">No conversations yet.</p>
              )}
            </div>
          </div>
        ) : null}
      </Modal>
    </div>
  );
}
