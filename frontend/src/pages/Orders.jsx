import { Fragment, useEffect, useState } from "react";
import { ClipboardList, ChevronDown, ChevronUp } from "lucide-react";
import * as api from "../services/api";
import Card from "../components/ui/Card";
import Badge from "../components/ui/Badge";
import Select from "../components/ui/Select";
import PageLoader from "../components/ui/PageLoader";
import EmptyState from "../components/ui/EmptyState";
import { useToast } from "../context/ToastContext";
import { useAuth } from "../context/AuthContext";
import { ORDER_STATUSES } from "../constants";

export default function Orders() {
  const toast = useToast();
  const { store } = useAuth();
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [statusFilter, setStatusFilter] = useState("");
  const [expanded, setExpanded] = useState(null);

  const load = () => {
    setLoading(true);
    api
      .getOrders(statusFilter ? { status: statusFilter } : {})
      .then((res) => setOrders(res.data))
      .catch(() => toast.error("Could not load orders."))
      .finally(() => setLoading(false));
  };

  useEffect(load, [statusFilter]);

  const handleStatusChange = async (order, newStatus) => {
    try {
      await api.updateOrderStatus(order.id, newStatus);
      toast.success(`Order #${order.id} marked as ${newStatus}.`);
      load();
    } catch (err) {
      toast.error(err.response?.data?.error || "Failed to update status.");
    }
  };

  if (loading) return <PageLoader />;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between flex-wrap gap-3">
        <div>
          <h1 className="font-display font-semibold text-2xl">Orders</h1>
          <p className="text-sm text-[var(--text-muted)]">{orders.length} orders</p>
        </div>
        <Select className="w-48" value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
          <option value="">All statuses</option>
          {ORDER_STATUSES.map((s) => (
            <option key={s} value={s}>{s}</option>
          ))}
        </Select>
      </div>

      {orders.length === 0 ? (
        <Card>
          <EmptyState
            icon={ClipboardList}
            title="No orders yet"
            description="Orders placed by customers or created by the AI agent will show up here."
          />
        </Card>
      ) : (
        <Card className="overflow-hidden">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-[var(--border)] text-left text-xs text-[var(--text-muted)] uppercase tracking-wide">
                <th className="px-5 py-3 font-medium">Order #</th>
                <th className="px-5 py-3 font-medium">Customer</th>
                <th className="px-5 py-3 font-medium">Products</th>
                <th className="px-5 py-3 font-medium">Total</th>
                <th className="px-5 py-3 font-medium">Status</th>
                <th className="px-5 py-3 font-medium">Date</th>
                <th className="px-5 py-3 font-medium"></th>
              </tr>
            </thead>
            <tbody>
              {orders.map((o) => (
                <Fragment key={o.id}>
                  <tr className="border-b border-[var(--border)] last:border-0 hover:bg-[var(--paper)]/50">
                    <td className="px-5 py-3 font-mono font-medium">#{o.id}</td>
                    <td className="px-5 py-3">
                      {o.customer_name || "Guest"}
                      {o.created_by_ai && (
                        <span className="ml-1.5 text-[10px] uppercase font-semibold text-[var(--accent-dark)]">AI</span>
                      )}
                    </td>
                    <td className="px-5 py-3 text-[var(--text-muted)]">{o.items?.length || "—"} item(s)</td>
                    <td className="px-5 py-3 font-mono">{o.total_amount.toLocaleString()} {store?.currency}</td>
                    <td className="px-5 py-3">
                      <Select
                        className="!py-1 !text-xs w-32"
                        value={o.status}
                        onChange={(e) => handleStatusChange(o, e.target.value)}
                      >
                        {ORDER_STATUSES.map((s) => (
                          <option key={s} value={s}>{s}</option>
                        ))}
                      </Select>
                    </td>
                    <td className="px-5 py-3 text-[var(--text-muted)] text-xs">
                      {new Date(o.created_at).toLocaleDateString()}
                    </td>
                    <td className="px-5 py-3">
                      <button
                        className="text-[var(--text-muted)] hover:text-[var(--text)]"
                        onClick={() => setExpanded(expanded === o.id ? null : o.id)}
                      >
                        {expanded === o.id ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
                      </button>
                    </td>
                  </tr>
                  {expanded === o.id && (
                    <tr className="bg-[var(--paper)]/60">
                      <td colSpan={7} className="px-5 py-4">
                        <div className="space-y-1.5">
                          {o.items?.map((item) => (
                            <div key={item.id} className="flex justify-between text-xs">
                              <span>{item.product_name} ({item.variant}) × {item.quantity}</span>
                              <span className="font-mono">{item.total_price.toLocaleString()} {store?.currency}</span>
                            </div>
                          ))}
                          {o.delivery_address && (
                            <p className="text-xs text-[var(--text-muted)] pt-1">Delivery: {o.delivery_address}</p>
                          )}
                        </div>
                      </td>
                    </tr>
                  )}
                </Fragment>
              ))}
            </tbody>
          </table>
        </Card>
      )}
    </div>
  );
}
