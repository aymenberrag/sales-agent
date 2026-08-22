import { useEffect, useState } from "react";
import { Plus, Pencil, Trash2, FolderTree } from "lucide-react";
import * as api from "../services/api";
import Card from "../components/ui/Card";
import Button from "../components/ui/Button";
import Modal from "../components/ui/Modal";
import Input from "../components/ui/Input";
import ConfirmDialog from "../components/ui/ConfirmDialog";
import PageLoader from "../components/ui/PageLoader";
import EmptyState from "../components/ui/EmptyState";
import { useToast } from "../context/ToastContext";

export default function Categories() {
  const toast = useToast();
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);

  const [catModal, setCatModal] = useState({ open: false, editing: null, name: "" });
  const [subModal, setSubModal] = useState({ open: false, categoryId: null, editing: null, name: "" });
  const [confirm, setConfirm] = useState({ open: false, type: null, id: null, label: "" });

  const load = () => {
    setLoading(true);
    api
      .getCategories()
      .then((res) => setCategories(res.data))
      .catch(() => toast.error("Could not load categories."))
      .finally(() => setLoading(false));
  };

  useEffect(load, []);

  const saveCategory = async () => {
    try {
      if (catModal.editing) {
        await api.updateCategory(catModal.editing.id, { name: catModal.name });
        toast.success("Category updated.");
      } else {
        await api.createCategory({ name: catModal.name });
        toast.success("Category created.");
      }
      setCatModal({ open: false, editing: null, name: "" });
      load();
    } catch (err) {
      toast.error(err.response?.data?.error || "Failed to save category.");
    }
  };

  const saveSubcategory = async () => {
    try {
      if (subModal.editing) {
        await api.updateSubcategory(subModal.editing.id, { name: subModal.name });
        toast.success("Subcategory updated.");
      } else {
        await api.createSubcategory(subModal.categoryId, { name: subModal.name });
        toast.success("Subcategory created.");
      }
      setSubModal({ open: false, categoryId: null, editing: null, name: "" });
      load();
    } catch (err) {
      toast.error(err.response?.data?.error || "Failed to save subcategory.");
    }
  };

  const handleDelete = async () => {
    try {
      if (confirm.type === "category") {
        await api.deleteCategory(confirm.id);
      } else {
        await api.deleteSubcategory(confirm.id);
      }
      toast.success("Deleted.");
      setConfirm({ open: false, type: null, id: null, label: "" });
      load();
    } catch (err) {
      toast.error(err.response?.data?.error || "Failed to delete.");
    }
  };

  if (loading) return <PageLoader />;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-display font-semibold text-2xl">Categories</h1>
          <p className="text-sm text-[var(--text-muted)]">Organize your catalog into categories and subcategories.</p>
        </div>
        <Button variant="accent" onClick={() => setCatModal({ open: true, editing: null, name: "" })}>
          <Plus size={16} /> New category
        </Button>
      </div>

      {categories.length === 0 ? (
        <Card>
          <EmptyState
            icon={FolderTree}
            title="No categories yet"
            description="Create your first category to start organizing products, like T-Shirts or Shoes."
            action={
              <Button variant="accent" onClick={() => setCatModal({ open: true, editing: null, name: "" })}>
                <Plus size={16} /> New category
              </Button>
            }
          />
        </Card>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {categories.map((cat) => (
            <Card key={cat.id} className="p-5">
              <div className="flex items-center justify-between mb-3">
                <h3 className="font-display font-semibold">{cat.name}</h3>
                <div className="flex gap-1">
                  <button
                    className="p-1.5 rounded-md hover:bg-[var(--paper)] text-[var(--text-muted)]"
                    onClick={() => setCatModal({ open: true, editing: cat, name: cat.name })}
                  >
                    <Pencil size={14} />
                  </button>
                  <button
                    className="p-1.5 rounded-md hover:bg-[var(--danger-soft)] text-[var(--danger)]"
                    onClick={() => setConfirm({ open: true, type: "category", id: cat.id, label: cat.name })}
                  >
                    <Trash2 size={14} />
                  </button>
                </div>
              </div>

              <div className="flex flex-wrap gap-2 mb-3">
                {cat.subcategories.length === 0 && (
                  <span className="text-xs text-[var(--text-muted)]">No subcategories yet.</span>
                )}
                {cat.subcategories.map((sub) => (
                  <span
                    key={sub.id}
                    className="group inline-flex items-center gap-1.5 pl-3 pr-1.5 py-1 rounded-full bg-[var(--paper)] border border-[var(--border)] text-xs"
                  >
                    {sub.name}
                    <button
                      className="opacity-0 group-hover:opacity-100 hover:text-[var(--accent-dark)]"
                      onClick={() => setSubModal({ open: true, categoryId: cat.id, editing: sub, name: sub.name })}
                    >
                      <Pencil size={11} />
                    </button>
                    <button
                      className="opacity-0 group-hover:opacity-100 hover:text-[var(--danger)]"
                      onClick={() => setConfirm({ open: true, type: "subcategory", id: sub.id, label: sub.name })}
                    >
                      <Trash2 size={11} />
                    </button>
                  </span>
                ))}
              </div>

              <button
                className="text-xs font-medium text-[var(--accent-dark)] hover:underline flex items-center gap-1"
                onClick={() => setSubModal({ open: true, categoryId: cat.id, editing: null, name: "" })}
              >
                <Plus size={12} /> Add subcategory
              </button>
            </Card>
          ))}
        </div>
      )}

      <Modal
        open={catModal.open}
        onClose={() => setCatModal({ open: false, editing: null, name: "" })}
        title={catModal.editing ? "Edit category" : "New category"}
        maxWidth="max-w-sm"
        footer={
          <>
            <Button variant="ghost" onClick={() => setCatModal({ open: false, editing: null, name: "" })}>
              Cancel
            </Button>
            <Button variant="accent" onClick={saveCategory} disabled={!catModal.name.trim()}>
              Save
            </Button>
          </>
        }
      >
        <Input
          label="Name"
          value={catModal.name}
          onChange={(e) => setCatModal({ ...catModal, name: e.target.value })}
          placeholder="e.g. T-Shirts"
          autoFocus
        />
      </Modal>

      <Modal
        open={subModal.open}
        onClose={() => setSubModal({ open: false, categoryId: null, editing: null, name: "" })}
        title={subModal.editing ? "Edit subcategory" : "New subcategory"}
        maxWidth="max-w-sm"
        footer={
          <>
            <Button variant="ghost" onClick={() => setSubModal({ open: false, categoryId: null, editing: null, name: "" })}>
              Cancel
            </Button>
            <Button variant="accent" onClick={saveSubcategory} disabled={!subModal.name.trim()}>
              Save
            </Button>
          </>
        }
      >
        <Input
          label="Name"
          value={subModal.name}
          onChange={(e) => setSubModal({ ...subModal, name: e.target.value })}
          placeholder="e.g. Oversized"
          autoFocus
        />
      </Modal>

      <ConfirmDialog
        open={confirm.open}
        onClose={() => setConfirm({ open: false, type: null, id: null, label: "" })}
        onConfirm={handleDelete}
        title={`Delete ${confirm.type}`}
        message={`Are you sure you want to delete "${confirm.label}"? This cannot be undone.`}
        confirmLabel="Delete"
      />
    </div>
  );
}
