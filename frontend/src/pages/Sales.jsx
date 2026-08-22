import { useEffect, useState } from "react";
import { Receipt } from "lucide-react";
import * as api from "../services/api";
import Card from "../components/ui/Card";
import PageLoader from "../components/ui/PageLoader";
import EmptyState from "../components/ui/EmptyState";
import { useToast } from "../context/ToastContext";
import { useAuth } from "../context/AuthContext";

export default function Sales() {
  const toast = useToast();
  const { store } = useAuth();
  const [sales, setSales] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .getSales()
      .then((res) => setSales(res.data))
      .catch(() => toast.error("Could not load sales."))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <PageLoader />;

  const total = sales.reduce((sum, s) => sum + s.total_amount, 0);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display font-semibold text-2xl">Sales</h1>
        <p className="text-sm text-[var(--text-muted)]">
          {sales.length} completed sales · {total.toLocaleString()} {store?.currency} total
        </p>
      </div>

      {sales.length === 0 ? (
        <Card>
          <EmptyState
            icon={Receipt}
            title="No sales yet"
            description="An order becomes a sale once you mark it as delivered."
          />
        </Card>
      ) : (
        <Card className="overflow-hidden">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-[var(--border)] text-left text-xs text-[var(--text-muted)] uppercase tracking-wide">
                <th className="px-5 py-3 font-medium">Sale #</th>
                <th className="px-5 py-3 font-medium">Order #</th>
                <th className="px-5 py-3 font-medium">Amount</th>
                <th className="px-5 py-3 font-medium">Date</th>
              </tr>
            </thead>
            <tbody>
              {sales.map((s) => (
                <tr key={s.id} className="border-b border-[var(--border)] last:border-0">
                  <td className="px-5 py-3 font-mono">#{s.id}</td>
                  <td className="px-5 py-3 font-mono">#{s.order_id}</td>
                  <td className="px-5 py-3 font-mono font-medium">{s.total_amount.toLocaleString()} {store?.currency}</td>
                  <td className="px-5 py-3 text-[var(--text-muted)] text-xs">
                    {new Date(s.created_at).toLocaleString()}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      )}
    </div>
  );
}
