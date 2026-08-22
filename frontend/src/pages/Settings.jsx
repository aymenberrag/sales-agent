import { useEffect, useState } from "react";
import * as api from "../services/api";
import Card from "../components/ui/Card";
import Input from "../components/ui/Input";
import Textarea from "../components/ui/Textarea";
import Button from "../components/ui/Button";
import PageLoader from "../components/ui/PageLoader";
import { useToast } from "../context/ToastContext";
import { useAuth } from "../context/AuthContext";

export default function Settings() {
  const toast = useToast();
  const { store, setStore } = useAuth();
  const [form, setForm] = useState(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (store) setForm({ ...store });
  }, [store]);

  if (!form) return <PageLoader />;

  const save = async (fields) => {
    setSaving(true);
    try {
      const res = await api.updateStore(fields);
      setStore(res.data);
      toast.success("Settings saved.");
    } catch (err) {
      toast.error(err.response?.data?.error || "Failed to save settings.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-6 max-w-3xl">
      <div>
        <h1 className="font-display font-semibold text-2xl">Settings</h1>
        <p className="text-sm text-[var(--text-muted)]">Manage your store profile and AI sales agent.</p>
      </div>

      <Card className="p-6">
        <h2 className="font-display font-semibold text-base mb-4">Store settings</h2>
        <div className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <Input label="Store name" value={form.name || ""} onChange={(e) => setForm({ ...form, name: e.target.value })} />
            <Input label="Currency" value={form.currency || ""} onChange={(e) => setForm({ ...form, currency: e.target.value })} />
          </div>
          <Textarea
            label="Description"
            rows={2}
            value={form.description || ""}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
          />
          <div className="grid grid-cols-2 gap-4">
            <Input
              label="Contact phone"
              value={form.contact_phone || ""}
              onChange={(e) => setForm({ ...form, contact_phone: e.target.value })}
            />
            <Input
              label="Contact email"
              value={form.contact_email || ""}
              onChange={(e) => setForm({ ...form, contact_email: e.target.value })}
            />
          </div>
          <Input
            label="Address"
            value={form.contact_address || ""}
            onChange={(e) => setForm({ ...form, contact_address: e.target.value })}
          />
          <div className="flex justify-end">
            <Button
              variant="accent"
              disabled={saving}
              onClick={() =>
                save({
                  name: form.name,
                  currency: form.currency,
                  description: form.description,
                  contact_phone: form.contact_phone,
                  contact_email: form.contact_email,
                  contact_address: form.contact_address,
                })
              }
            >
              {saving ? "Saving..." : "Save store settings"}
            </Button>
          </div>
        </div>
      </Card>

      <Card className="p-6">
        <h2 className="font-display font-semibold text-base mb-4">AI settings</h2>
        <div className="space-y-4">
          <label className="flex items-center gap-2 text-sm">
            <input
              type="checkbox"
              checked={!!form.ai_enabled}
              onChange={(e) => setForm({ ...form, ai_enabled: e.target.checked })}
            />
            AI agent enabled
          </label>
          <Input
            label="Agent name"
            value={form.agent_name || ""}
            onChange={(e) => setForm({ ...form, agent_name: e.target.value })}
          />
          <Textarea
            label="Welcome message"
            rows={2}
            value={form.welcome_message || ""}
            onChange={(e) => setForm({ ...form, welcome_message: e.target.value })}
          />
          <Textarea
            label="Sales instructions"
            rows={3}
            placeholder="Any extra tone/behavior guidance for the AI, e.g. 'Always mention free shipping over 5000 DZD.'"
            value={form.sales_instructions || ""}
            onChange={(e) => setForm({ ...form, sales_instructions: e.target.value })}
          />
          <p className="text-xs text-[var(--text-muted)]">
            The AI provider and model are configured server-side via environment variables and are never exposed here.
          </p>
          <div className="flex justify-end">
            <Button
              variant="accent"
              disabled={saving}
              onClick={() =>
                save({
                  ai_enabled: form.ai_enabled,
                  agent_name: form.agent_name,
                  welcome_message: form.welcome_message,
                  sales_instructions: form.sales_instructions,
                })
              }
            >
              {saving ? "Saving..." : "Save AI settings"}
            </Button>
          </div>
        </div>
      </Card>
    </div>
  );
}
