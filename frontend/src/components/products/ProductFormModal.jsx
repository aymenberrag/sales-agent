import { useEffect, useState } from "react";
import { Plus, Trash2 } from "lucide-react";
import Modal from "../ui/Modal";
import Input from "../ui/Input";
import Select from "../ui/Select";
import Textarea from "../ui/Textarea";
import Button from "../ui/Button";
import * as api from "../../services/api";
import { useToast } from "../../context/ToastContext";

const emptyVariant = () => ({ sku: "", color: "", size: "", price: "", stock_quantity: "" });

export default function ProductFormModal({ open, onClose, onSaved, product, categories }) {
  const toast = useToast();
  const isEdit = !!product;
  const [form, setForm] = useState({
    name: "",
    description: "",
    brand: "",
    base_price: "",
    image_url: "",
    category_id: "",
    subcategory_id: "",
  });
  const [variants, setVariants] = useState([emptyVariant()]);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (!open) return;
    if (product) {
      setForm({
        name: product.name || "",
        description: product.description || "",
        brand: product.brand || "",
        base_price: product.base_price ?? "",
        image_url: product.image_url || "",
        category_id: product.category_id || "",
        subcategory_id: product.subcategory_id || "",
      });
      setVariants(
        product.variants?.length
          ? product.variants.map((v) => ({ ...v }))
          : [emptyVariant()]
      );
    } else {
      setForm({ name: "", description: "", brand: "", base_price: "", image_url: "", category_id: "", subcategory_id: "" });
      setVariants([emptyVariant()]);
    }
  }, [open, product]);

  const selectedCategory = categories.find((c) => String(c.id) === String(form.category_id));

  const updateVariant = (idx, field, value) => {
    setVariants((vs) => vs.map((v, i) => (i === idx ? { ...v, [field]: value } : v)));
  };

  const addVariantRow = () => setVariants((vs) => [...vs, emptyVariant()]);
  const removeVariantRow = (idx) => setVariants((vs) => vs.filter((_, i) => i !== idx));

  const handleSave = async () => {
    if (!form.name.trim()) {
      toast.error("Product name is required.");
      return;
    }
    setSaving(true);
    try {
      const payload = {
        ...form,
        base_price: parseFloat(form.base_price) || 0,
        category_id: form.category_id || null,
        subcategory_id: form.subcategory_id || null,
      };

      if (isEdit) {
        await api.updateProduct(product.id, payload);
        // Sync variants: update existing, create new ones (existing have .id)
        for (const v of variants) {
          if (!v.sku) continue;
          const variantPayload = {
            sku: v.sku,
            color: v.color,
            size: v.size,
            price: parseFloat(v.price) || 0,
            stock_quantity: parseInt(v.stock_quantity, 10) || 0,
          };
          if (v.id) {
            await api.updateVariant(v.id, variantPayload);
          } else {
            await api.addVariant(product.id, variantPayload);
          }
        }
        toast.success("Product updated.");
      } else {
        const cleanVariants = variants
          .filter((v) => v.sku)
          .map((v) => ({
            sku: v.sku,
            color: v.color,
            size: v.size,
            price: parseFloat(v.price) || parseFloat(form.base_price) || 0,
            stock_quantity: parseInt(v.stock_quantity, 10) || 0,
          }));
        await api.createProduct({ ...payload, variants: cleanVariants });
        toast.success("Product created.");
      }
      onSaved();
      onClose();
    } catch (err) {
      toast.error(err.response?.data?.error || "Failed to save product.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <Modal
      open={open}
      onClose={onClose}
      title={isEdit ? "Edit product" : "New product"}
      maxWidth="max-w-2xl"
      footer={
        <>
          <Button variant="ghost" onClick={onClose}>Cancel</Button>
          <Button variant="accent" onClick={handleSave} disabled={saving}>
            {saving ? "Saving..." : "Save product"}
          </Button>
        </>
      }
    >
      <div className="space-y-5">
        <div className="grid grid-cols-2 gap-4">
          <Input
            label="Product name"
            value={form.name}
            onChange={(e) => setForm({ ...form, name: e.target.value })}
            placeholder="Nike Oversized T-Shirt"
          />
          <Input
            label="Brand"
            value={form.brand}
            onChange={(e) => setForm({ ...form, brand: e.target.value })}
            placeholder="Nike"
          />
        </div>

        <Textarea
          label="Description"
          rows={2}
          value={form.description}
          onChange={(e) => setForm({ ...form, description: e.target.value })}
        />

        <div className="grid grid-cols-3 gap-4">
          <Select
            label="Category"
            value={form.category_id}
            onChange={(e) => setForm({ ...form, category_id: e.target.value, subcategory_id: "" })}
          >
            <option value="">—</option>
            {categories.map((c) => (
              <option key={c.id} value={c.id}>{c.name}</option>
            ))}
          </Select>
          <Select
            label="Subcategory"
            value={form.subcategory_id}
            onChange={(e) => setForm({ ...form, subcategory_id: e.target.value })}
            disabled={!selectedCategory}
          >
            <option value="">—</option>
            {selectedCategory?.subcategories.map((s) => (
              <option key={s.id} value={s.id}>{s.name}</option>
            ))}
          </Select>
          <Input
            label="Base price"
            type="number"
            value={form.base_price}
            onChange={(e) => setForm({ ...form, base_price: e.target.value })}
          />
        </div>

        <Input
          label="Image URL"
          value={form.image_url}
          onChange={(e) => setForm({ ...form, image_url: e.target.value })}
          placeholder="https://..."
        />

        <div>
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs font-medium text-[var(--text-muted)]">Variants (color / size / SKU / price / stock)</span>
            <button
              type="button"
              className="text-xs font-medium text-[var(--accent-dark)] hover:underline flex items-center gap-1"
              onClick={addVariantRow}
            >
              <Plus size={12} /> Add variant
            </button>
          </div>
          <div className="space-y-2 max-h-56 overflow-y-auto pr-1">
            {variants.map((v, idx) => (
              <div key={idx} className="grid grid-cols-12 gap-1.5 items-center">
                <input
                  className="col-span-3 rounded-md border border-[var(--border)] px-2 py-1.5 text-xs"
                  placeholder="Color"
                  value={v.color || ""}
                  onChange={(e) => updateVariant(idx, "color", e.target.value)}
                />
                <input
                  className="col-span-2 rounded-md border border-[var(--border)] px-2 py-1.5 text-xs"
                  placeholder="Size"
                  value={v.size || ""}
                  onChange={(e) => updateVariant(idx, "size", e.target.value)}
                />
                <input
                  className="col-span-3 rounded-md border border-[var(--border)] px-2 py-1.5 text-xs font-mono"
                  placeholder="SKU"
                  value={v.sku || ""}
                  onChange={(e) => updateVariant(idx, "sku", e.target.value)}
                />
                <input
                  className="col-span-2 rounded-md border border-[var(--border)] px-2 py-1.5 text-xs"
                  placeholder="Price"
                  type="number"
                  value={v.price ?? ""}
                  onChange={(e) => updateVariant(idx, "price", e.target.value)}
                />
                <input
                  className="col-span-1 rounded-md border border-[var(--border)] px-2 py-1.5 text-xs"
                  placeholder="Stock"
                  type="number"
                  value={v.stock_quantity ?? ""}
                  onChange={(e) => updateVariant(idx, "stock_quantity", e.target.value)}
                />
                <button
                  type="button"
                  className="col-span-1 text-[var(--danger)] hover:bg-[var(--danger-soft)] rounded p-1.5 flex justify-center"
                  onClick={() => removeVariantRow(idx)}
                >
                  <Trash2 size={13} />
                </button>
              </div>
            ))}
          </div>
        </div>
      </div>
    </Modal>
  );
}
