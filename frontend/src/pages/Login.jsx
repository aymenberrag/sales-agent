import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Tag } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";
import Input from "../components/ui/Input";
import Button from "../components/ui/Button";

export default function Login() {
  const { login } = useAuth();
  const toast = useToast();
  const navigate = useNavigate();
  const [form, setForm] = useState({ email: "owner@urbanstyledz.com", password: "password123" });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      await login(form.email, form.password);
      toast.success("Welcome back!");
      navigate("/");
    } catch (err) {
      setError(err.response?.data?.error || "Login failed. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-[var(--ink)] px-4">
      <div className="w-full max-w-sm">
        <div className="flex items-center gap-2.5 justify-center mb-8">
          <div className="tag-notch bg-[var(--accent)] w-9 h-9 flex items-center justify-center pr-2">
            <Tag size={18} className="text-[var(--ink)]" strokeWidth={2.5} />
          </div>
          <span className="font-display font-semibold text-white text-lg">Store Manager</span>
        </div>

        <div className="bg-[var(--card)] rounded-2xl shadow-2xl p-8">
          <h1 className="font-display font-semibold text-xl mb-1">Sign in</h1>
          <p className="text-sm text-[var(--text-muted)] mb-6">
            Manage your store and AI sales agent.
          </p>

          <form onSubmit={handleSubmit} className="space-y-4">
            <Input
              label="Email"
              type="email"
              required
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
            />
            <Input
              label="Password"
              type="password"
              required
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
            />
            {error && <p className="text-sm text-[var(--danger)]">{error}</p>}
            <Button type="submit" variant="accent" className="w-full" disabled={loading}>
              {loading ? "Signing in..." : "Sign in"}
            </Button>
          </form>

          <p className="text-xs text-[var(--text-muted)] mt-4 text-center">
            Demo login: owner@urbanstyledz.com / password123
          </p>
        </div>

        <p className="text-center text-sm text-white/60 mt-6">
          Don't have a store yet?{" "}
          <Link to="/register" className="text-[var(--accent)] font-medium hover:underline">
            Create one
          </Link>
        </p>
      </div>
    </div>
  );
}
