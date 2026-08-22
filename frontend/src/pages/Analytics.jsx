import { useEffect, useState } from "react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from "recharts";
import { TrendingUp, Package, DollarSign, ShoppingCart, Bot, MessageSquare } from "lucide-react";
import * as api from "../services/api";
import Card from "../components/ui/Card";
import PageLoader from "../components/ui/PageLoader";
import { useToast } from "../context/ToastContext";
import { useAuth } from "../context/AuthContext";

function MiniStat({ icon: Icon, label, value }) {
  return (
    <Card className="p-5">
      <div className="flex items-center gap-3">
        <div className="w-9 h-9 rounded-lg bg-[var(--accent-soft)] text-[var(--accent-dark)] flex items-center justify-center shrink-0">
          <Icon size={16} />
        </div>
        <div>
          <p className="text-xs text-[var(--text-muted)]">{label}</p>
          <p className="font-display font-semibold text-lg">{value}</p>
        </div>
      </div>
    </Card>
  );
}

export default function Analytics() {
  const toast = useToast();
  const { store } = useAuth();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .getAnalytics()
      .then((res) => setData(res.data))
      .catch(() => toast.error("Could not load analytics."))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <PageLoader />;
  if (!data) return null;

  const currency = store?.currency || "DZD";
  const fmt = (n) => `${Number(n).toLocaleString()} ${currency}`;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display font-semibold text-2xl">Analytics</h1>
        <p className="text-sm text-[var(--text-muted)]">Performance across your store and AI agent.</p>
      </div>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <MiniStat icon={DollarSign} label="Revenue" value={fmt(data.revenue)} />
        <MiniStat icon={ShoppingCart} label="Orders" value={data.orders} />
        <MiniStat icon={Package} label="Units sold" value={data.units_sold} />
        <MiniStat icon={TrendingUp} label="Avg. order value" value={fmt(data.avg_order_value)} />
      </div>

      <Card className="p-6">
        <h2 className="font-display font-semibold text-base mb-4">Sales over time (30 days)</h2>
        <ResponsiveContainer width="100%" height={260}>
          <LineChart data={data.sales_over_time}>
            <CartesianGrid strokeDasharray="3 3" stroke="#eee" vertical={false} />
            <XAxis
              dataKey="date"
              tickFormatter={(d) => d.slice(5)}
              tick={{ fontSize: 10, fill: "var(--text-muted)" }}
              axisLine={false}
              tickLine={false}
              interval={4}
            />
            <YAxis tick={{ fontSize: 11, fill: "var(--text-muted)" }} axisLine={false} tickLine={false} width={40} />
            <Tooltip
              formatter={(v) => fmt(v)}
              contentStyle={{ borderRadius: 8, border: "1px solid var(--border)", fontSize: 12 }}
            />
            <Line type="monotone" dataKey="total" stroke="var(--accent-dark)" strokeWidth={2} dot={false} />
          </LineChart>
        </ResponsiveContainer>
      </Card>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card className="p-6">
          <h2 className="font-display font-semibold text-base mb-4">Top products</h2>
          {data.top_products.length === 0 ? (
            <p className="text-sm text-[var(--text-muted)]">No sales data yet.</p>
          ) : (
            <ResponsiveContainer width="100%" height={220}>
              <BarChart data={data.top_products} layout="vertical" margin={{ left: 24 }}>
                <XAxis type="number" tick={{ fontSize: 10, fill: "var(--text-muted)" }} axisLine={false} tickLine={false} />
                <YAxis
                  type="category"
                  dataKey="name"
                  tick={{ fontSize: 11, fill: "var(--text)" }}
                  width={140}
                  axisLine={false}
                  tickLine={false}
                />
                <Tooltip formatter={(v) => fmt(v)} contentStyle={{ borderRadius: 8, border: "1px solid var(--border)", fontSize: 12 }} />
                <Bar dataKey="revenue" fill="var(--accent)" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          )}
        </Card>

        <Card className="p-6">
          <h2 className="font-display font-semibold text-base mb-4">Top categories</h2>
          {data.top_categories.length === 0 ? (
            <p className="text-sm text-[var(--text-muted)]">No category sales data yet.</p>
          ) : (
            <ul className="space-y-3 mt-2">
              {data.top_categories.map((c) => {
                const max = data.top_categories[0].revenue || 1;
                const pct = Math.round((c.revenue / max) * 100);
                return (
                  <li key={c.name}>
                    <div className="flex justify-between text-sm mb-1">
                      <span className="font-medium">{c.name}</span>
                      <span className="font-mono text-xs text-[var(--text-muted)]">{fmt(c.revenue)}</span>
                    </div>
                    <div className="h-2 rounded-full bg-[var(--paper)] overflow-hidden">
                      <div className="h-full bg-[var(--accent)] rounded-full" style={{ width: `${pct}%` }} />
                    </div>
                  </li>
                );
              })}
            </ul>
          )}
        </Card>
      </div>

      <Card className="p-6">
        <h2 className="font-display font-semibold text-base mb-4">AI agent metrics</h2>
        <div className="grid grid-cols-2 md:grid-cols-2 gap-4">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-lg bg-[var(--info-soft)] text-[var(--info)] flex items-center justify-center">
              <MessageSquare size={16} />
            </div>
            <div>
              <p className="text-xs text-[var(--text-muted)]">AI conversations</p>
              <p className="font-display font-semibold text-lg">{data.ai_conversations}</p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-lg bg-[var(--success-soft)] text-[var(--success)] flex items-center justify-center">
              <Bot size={16} />
            </div>
            <div>
              <p className="text-xs text-[var(--text-muted)]">AI-created orders</p>
              <p className="font-display font-semibold text-lg">{data.ai_created_orders}</p>
            </div>
          </div>
        </div>
      </Card>
    </div>
  );
}
