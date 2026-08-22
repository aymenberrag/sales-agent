import axios from "axios";

const baseURL = import.meta.env.VITE_API_BASE_URL || "/api";

const api = axios.create({
  baseURL,
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("auth_token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem("auth_token");
      localStorage.removeItem("auth_user");
      if (!window.location.pathname.startsWith("/login")) {
        window.location.href = "/login";
      }
    }
    return Promise.reject(err);
  }
);

// ---- Auth ----
export const registerAccount = (data) => api.post("/auth/register", data);
export const login = (data) => api.post("/auth/login", data);
export const logout = () => api.post("/auth/logout");
export const getMe = () => api.get("/auth/me");

// ---- Store ----
export const getStore = () => api.get("/stores");
export const updateStore = (data) => api.put("/stores", data);

// ---- Categories ----
export const getCategories = () => api.get("/categories");
export const createCategory = (data) => api.post("/categories", data);
export const updateCategory = (id, data) => api.put(`/categories/${id}`, data);
export const deleteCategory = (id) => api.delete(`/categories/${id}`);
export const createSubcategory = (categoryId, data) =>
  api.post(`/categories/${categoryId}/subcategories`, data);
export const updateSubcategory = (id, data) =>
  api.put(`/categories/subcategories/${id}`, data);
export const deleteSubcategory = (id) =>
  api.delete(`/categories/subcategories/${id}`);

// ---- Products ----
export const getProducts = (params) => api.get("/products", { params });
export const getProduct = (id) => api.get(`/products/${id}`);
export const createProduct = (data) => api.post("/products", data);
export const updateProduct = (id, data) => api.put(`/products/${id}`, data);
export const deleteProduct = (id) => api.delete(`/products/${id}`);
export const addVariant = (productId, data) =>
  api.post(`/products/${productId}/variants`, data);
export const updateVariant = (variantId, data) =>
  api.put(`/products/variants/${variantId}`, data);
export const deleteVariant = (variantId) =>
  api.delete(`/products/variants/${variantId}`);

// ---- Customers ----
export const getCustomers = () => api.get("/customers");
export const getCustomer = (id) => api.get(`/customers/${id}`);
export const createCustomer = (data) => api.post("/customers", data);
export const updateCustomer = (id, data) => api.put(`/customers/${id}`, data);

// ---- Orders ----
export const getOrders = (params) => api.get("/orders", { params });
export const getOrder = (id) => api.get(`/orders/${id}`);
export const createOrder = (data) => api.post("/orders", data);
export const updateOrderStatus = (id, status) =>
  api.patch(`/orders/${id}/status`, { status });

// ---- Sales ----
export const getSales = () => api.get("/sales");

// ---- Dashboard / Analytics ----
export const getDashboard = () => api.get("/dashboard");
export const getAnalytics = () => api.get("/dashboard/analytics");

// ---- Agent / Conversations ----
export const sendAgentMessage = (data) => api.post("/agent/chat", data);
export const getConversations = () => api.get("/conversations");
export const getConversation = (id) => api.get(`/conversations/${id}`);

export const getHealth = () => api.get("/health");

export default api;
