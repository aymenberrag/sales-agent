import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from "recharts";
import { DollarSign, ClipboardList, Clock, ShoppingBag, Users, AlertTriangle } from "lucide-react";
import * as api from "../services/api";
import Card from "../components/ui/Card";
import Badge from "../components/ui/Badge";
import PageLoader from "../components/ui/PageLoader";
import EmptyState from "../components/ui/EmptyState";
import { useAuth } from "../context/AuthContext";

function StatCard({ icon: Icon, label, value, accent }) {
  return (
    <Card className="p-5">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-xs font-medium text-[var(--text-muted)] mb-1.5">{label}</p>
          <p className="font-display font-semibold text-2xl">{value}</p>
        </div>
        <div
          className={`w-9 h-9 rounded-lg flex items-center justify-center ${
            accent ? "bg-[var(--accent-soft)] text-[var(--accent-dark)]" : "bg-[var(--paper)] text-[var(--text-muted)]"
          }`}
        >
          <Icon size={16} />
        </div>
      </div>
    </Card>
  );
}

export default function Dashboard() {
  const { store } = useAuth();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    api
      .getDashboard()
      .then((res) => setData(res.data))
      .catch(() => setError("Could not load dashboard data."))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <PageLoader />;
  if (error) return <EmptyState icon={AlertTriangle} title="Something went wrong" description={error} />;

  const currency = store?.currency || "DZD";
  const fmt = (n) => `${Number(n).toLocaleString()} ${currency}`;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display font-semibold text-2xl">Dashboard</h1>
        <p className="text-sm text-[var(--text-muted)]">{store?.name} — today at a glance</p>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
        <StatCard icon={DollarSign} label="Today's Sales" value={fmt(data.today_sales)} accent />
        <StatCard icon={ClipboardList} label="Total Orders" value={data.total_orders} />
        <StatCard icon={Clock} label="Pending Orders" value={data.pending_orders} />
        <StatCard icon={ShoppingBag} label="Products" value={data.products} />
        <StatCard icon={Users} label="Customers" value={data.customers} />
        <StatCard icon={AlertTriangle} label="Low Stock" value={data.low_stock_products.length} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Card className="lg:col-span-2 p-6">
          <h2 className="font-display font-semibold text-base mb-4">Sales — last 7 days</h2>
          <ResponsiveContainer width="100%" height={240}>
            <AreaChart data={data.sales_last_7_days}>
              <defs>
                <linearGradient id="salesGradient" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="var(--accent)" stopOpacity={0.35} />
                  <stop offset="100%" stopColor="var(--accent)" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#eee" vertical={false} />
              <XAxis
                dataKey="date"
                tickFormatter={(d) => d.slice(5)}
                tick={{ fontSize: 11, fill: "var(--text-muted)" }}
                axisLine={false}
                tickLine={false}
              />
              <YAxis tick={{ fontSize: 11, fill: "var(--text-muted)" }} axisLine={false} tickLine={false} width={40} />
              <Tooltip
                formatter={(v) => fmt(v)}
                contentStyle={{ borderRadius: 8, border: "1px solid var(--border)", fontSize: 12 }}
              />
              <Area type="monotone" dataKey="total" stroke="var(--accent-dark)" strokeWidth={2} fill="url(#salesGradient)" />
            </AreaChart>
          </ResponsiveContainer>
        </Card>

        <Card className="p-6">
          <h2 className="font-display font-semibold text-base mb-4">Low stock</h2>
          {data.low_stock_products.length === 0 ? (
            <p className="text-sm text-[var(--text-muted)]">Everything's well stocked.</p>
          ) : (
            <ul className="space-y-3">
              {data.low_stock_products.slice(0, 6).map((v) => (
                <li key={v.variant_id} className="flex items-center justify-between text-sm">
                  <div className="min-w-0">
                    <p className="font-medium truncate">{v.product_name}</p>
                    <p className="text-xs text-[var(--text-muted)]">
                      {v.color} / {v.size}
                    </p>
                  </div>
                  <Badge status={v.stock_quantity === 0 ? "out_of_stock" : "low_stock"}>
                    {v.stock_quantity} left
                  </Badge>
                </li>
              ))}
            </ul>
          )}
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card className="p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="font-display font-semibold text-base">Recent orders</h2>
            <Link to="/orders" className="text-xs font-medium text-[var(--accent-dark)] hover:underline">
              View all
            </Link>
          </div>
          {data.recent_orders.length === 0 ? (
            <p className="text-sm text-[var(--text-muted)]">No orders yet.</p>
          ) : (
            <ul className="space-y-3">
              {data.recent_orders.map((o) => (
                <li key={o.id} className="flex items-center justify-between text-sm">
                  <div>
                    <p className="font-medium">#{o.id} · {o.customer_name || "Guest"}</p>
                    <p className="text-xs text-[var(--text-muted)]">{fmt(o.total_amount)}</p>
                  </div>
                  <Badge status={o.status} />
                </li>
              ))}
            </ul>
          )}
        </Card>

        <Card className="p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="font-display font-semibold text-base">Top-selling products</h2>
          </div>
          {data.top_products.length === 0 ? (
            <p className="text-sm text-[var(--text-muted)]">No sales data yet.</p>
          ) : (
            <ul className="space-y-3">
              {data.top_products.map((p) => (
                <li key={p.name} className="flex items-center justify-between text-sm">
                  <p className="font-medium truncate">{p.name}</p>
                  <p className="text-xs text-[var(--text-muted)]">{p.units_sold} sold · {fmt(p.revenue)}</p>
                </li>
              ))}
            </ul>
          )}
        </Card>
      </div>

      <Card className="p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="font-display font-semibold text-base">Recent AI conversations</h2>
          <Link to="/agent" className="text-xs font-medium text-[var(--accent-dark)] hover:underline">
            Open agent
          </Link>
        </div>
        {data.recent_conversations.length === 0 ? (
          <p className="text-sm text-[var(--text-muted)]">No conversations yet.</p>
        ) : (
          <ul className="space-y-3">
            {data.recent_conversations.map((c) => (
              <li key={c.id} className="flex items-center justify-between text-sm gap-4">
                <div className="min-w-0">
                  <p className="font-medium">{c.customer_name}</p>
                  <p className="text-xs text-[var(--text-muted)] truncate">{c.last_message}</p>
                </div>
                <span className="text-xs text-[var(--text-muted)] shrink-0">{c.message_count} msgs</span>
              </li>
            ))}
          </ul>
        )}
      </Card>
    </div>
  );
}
