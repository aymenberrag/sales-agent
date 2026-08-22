import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Tag } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";
import Input from "../components/ui/Input";
import Button from "../components/ui/Button";

export default function Register() {
  const { register } = useAuth();
  const toast = useToast();
  const navigate = useNavigate();
  const [form, setForm] = useState({ name: "", email: "", password: "", store_name: "" });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      await register(form);
      toast.success("Store created! Welcome aboard.");
      navigate("/");
    } catch (err) {
      setError(err.response?.data?.error || "Registration failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-[var(--ink)] px-4 py-10">
      <div className="w-full max-w-sm">
        <div className="flex items-center gap-2.5 justify-center mb-8">
          <div className="tag-notch bg-[var(--accent)] w-9 h-9 flex items-center justify-center pr-2">
            <Tag size={18} className="text-[var(--ink)]" strokeWidth={2.5} />
          </div>
          <span className="font-display font-semibold text-white text-lg">Store Manager</span>
        </div>

        <div className="bg-[var(--card)] rounded-2xl shadow-2xl p-8">
          <h1 className="font-display font-semibold text-xl mb-1">Create your store</h1>
          <p className="text-sm text-[var(--text-muted)] mb-6">
            Set up a new clothing store with its own AI sales agent.
          </p>

          <form onSubmit={handleSubmit} className="space-y-4">
            <Input
              label="Your name"
              required
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
            />
            <Input
              label="Store name"
              placeholder="e.g. Urban Style DZ"
              required
              value={form.store_name}
              onChange={(e) => setForm({ ...form, store_name: e.target.value })}
            />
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
              minLength={6}
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
            />
            {error && <p className="text-sm text-[var(--danger)]">{error}</p>}
            <Button type="submit" variant="accent" className="w-full" disabled={loading}>
              {loading ? "Creating..." : "Create store"}
            </Button>
          </form>
        </div>

        <p className="text-center text-sm text-white/60 mt-6">
          Already have an account?{" "}
          <Link to="/login" className="text-[var(--accent)] font-medium hover:underline">
            Sign in
          </Link>
        </p>
      </div>
    </div>
  );
}
