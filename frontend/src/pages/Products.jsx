import { useEffect, useMemo, useState } from "react";
import { Plus, Search, Pencil, Trash2, ShoppingBag } from "lucide-react";
import * as api from "../services/api";
import Card from "../components/ui/Card";
import Button from "../components/ui/Button";
import Input from "../components/ui/Input";
import Select from "../components/ui/Select";
import Badge from "../components/ui/Badge";
import PageLoader from "../components/ui/PageLoader";
import EmptyState from "../components/ui/EmptyState";
import ConfirmDialog from "../components/ui/ConfirmDialog";
import ProductFormModal from "../components/products/ProductFormModal";
import { useToast } from "../context/ToastContext";
import { useAuth } from "../context/AuthContext";

export default function Products() {
  const toast = useToast();
  const { store } = useAuth();
  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [categoryFilter, setCategoryFilter] = useState("");
  const [subcategoryFilter, setSubcategoryFilter] = useState("");

  const [modal, setModal] = useState({ open: false, product: null });
  const [confirm, setConfirm] = useState({ open: false, product: null });

  const load = () => {
    setLoading(true);
    Promise.all([api.getProducts(), api.getCategories()])
      .then(([p, c]) => {
        setProducts(p.data);
        setCategories(c.data);
      })
      .catch(() => toast.error("Could not load products."))
      .finally(() => setLoading(false));
  };

  useEffect(load, []);

  const selectedCategory = categories.find((c) => String(c.id) === categoryFilter);

  const filtered = useMemo(() => {
    return products.filter((p) => {
      if (search && !`${p.name} ${p.brand}`.toLowerCase().includes(search.toLowerCase())) return false;
      if (categoryFilter && String(p.category_id) !== categoryFilter) return false;
      if (subcategoryFilter && String(p.subcategory_id) !== subcategoryFilter) return false;
      return true;
    });
  }, [products, search, categoryFilter, subcategoryFilter]);

  const handleDelete = async () => {
    try {
      await api.deleteProduct(confirm.product.id);
      toast.success("Product deleted.");
      setConfirm({ open: false, product: null });
      load();
    } catch (err) {
      toast.error(err.response?.data?.error || "Failed to delete product.");
    }
  };

  const stockBadge = (product) => {
    const stock = product.total_stock ?? 0;
    if (stock === 0) return <Badge status="out_of_stock">Out of stock</Badge>;
    if (stock <= 5) return <Badge status="low_stock">{stock} left</Badge>;
    return <Badge status="in_stock">{stock} in stock</Badge>;
  };

  if (loading) return <PageLoader />;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between flex-wrap gap-3">
        <div>
          <h1 className="font-display font-semibold text-2xl">Products</h1>
          <p className="text-sm text-[var(--text-muted)]">{products.length} products in your catalog</p>
        </div>
        <Button variant="accent" onClick={() => setModal({ open: true, product: null })}>
          <Plus size={16} /> Add product
        </Button>
      </div>

      <Card className="p-4">
        <div className="flex flex-wrap gap-3">
          <div className="relative flex-1 min-w-[200px]">
            <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--text-muted)]" />
            <input
              className="w-full pl-9 pr-3 py-2 rounded-lg border border-[var(--border)] text-sm outline-none focus:border-[var(--accent-dark)] focus:ring-2 focus:ring-[var(--accent-soft)]"
              placeholder="Search by name or brand..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
          <Select
            className="w-44"
            value={categoryFilter}
            onChange={(e) => {
              setCategoryFilter(e.target.value);
              setSubcategoryFilter("");
            }}
          >
            <option value="">All categories</option>
            {categories.map((c) => (
              <option key={c.id} value={c.id}>{c.name}</option>
            ))}
          </Select>
          <Select
            className="w-44"
            value={subcategoryFilter}
            onChange={(e) => setSubcategoryFilter(e.target.value)}
            disabled={!selectedCategory}
          >
            <option value="">All subcategories</option>
            {selectedCategory?.subcategories.map((s) => (
              <option key={s.id} value={s.id}>{s.name}</option>
            ))}
          </Select>
        </div>
      </Card>

      {filtered.length === 0 ? (
        <Card>
          <EmptyState
            icon={ShoppingBag}
            title={products.length === 0 ? "No products yet" : "No products match your filters"}
            description={
              products.length === 0
                ? "Add your first product to start building your catalog."
                : "Try a different search term or clear your filters."
            }
            action={
              products.length === 0 && (
                <Button variant="accent" onClick={() => setModal({ open: true, product: null })}>
                  <Plus size={16} /> Add product
                </Button>
              )
            }
          />
        </Card>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {filtered.map((p) => (
            <Card key={p.id} className="overflow-hidden group">
              <div className="aspect-[4/3] bg-[var(--paper)] overflow-hidden">
                {p.image_url ? (
                  <img src={p.image_url} alt={p.name} className="w-full h-full object-cover" />
                ) : (
                  <div className="w-full h-full flex items-center justify-center text-[var(--text-muted)]">
                    <ShoppingBag size={28} />
                  </div>
                )}
              </div>
              <div className="p-4">
                <div className="flex items-start justify-between gap-2 mb-1">
                  <h3 className="font-display font-semibold text-sm leading-snug">{p.name}</h3>
                  <div className="flex gap-1 opacity-0 group-hover:opacity-100 transition-opacity shrink-0">
                    <button
                      className="p-1 rounded hover:bg-[var(--paper)] text-[var(--text-muted)]"
                      onClick={() => setModal({ open: true, product: p })}
                    >
                      <Pencil size={13} />
                    </button>
                    <button
                      className="p-1 rounded hover:bg-[var(--danger-soft)] text-[var(--danger)]"
                      onClick={() => setConfirm({ open: true, product: p })}
                    >
                      <Trash2 size={13} />
                    </button>
                  </div>
                </div>
                <p className="text-xs text-[var(--text-muted)] mb-2">{p.brand} · {p.category_name || "Uncategorized"}</p>
                <div className="flex items-center justify-between">
                  <span className="font-mono text-sm font-semibold">
                    {p.base_price.toLocaleString()} {store?.currency}
                  </span>
                  {stockBadge(p)}
                </div>
              </div>
            </Card>
          ))}
        </div>
      )}

      <ProductFormModal
        open={modal.open}
        onClose={() => setModal({ open: false, product: null })}
        onSaved={load}
        product={modal.product}
        categories={categories}
      />

      <ConfirmDialog
        open={confirm.open}
        onClose={() => setConfirm({ open: false, product: null })}
        onConfirm={handleDelete}
        title="Delete product"
        message={`Are you sure you want to delete "${confirm.product?.name}"? This will remove all its variants too.`}
        confirmLabel="Delete"
      />
    </div>
  );
}
