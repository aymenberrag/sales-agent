import { createContext, useContext, useEffect, useState, useCallback } from "react";
import * as api from "../services/api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    const raw = localStorage.getItem("auth_user");
    return raw ? JSON.parse(raw) : null;
  });
  const [store, setStore] = useState(null);
  const [loading, setLoading] = useState(true);

  const loadStore = useCallback(async () => {
    try {
      const res = await api.getStore();
      setStore(res.data);
    } catch {
      setStore(null);
    }
  }, []);

  useEffect(() => {
    const token = localStorage.getItem("auth_token");
    if (!token) {
      setLoading(false);
      return;
    }
    api
      .getMe()
      .then((res) => {
        setUser(res.data.user);
        localStorage.setItem("auth_user", JSON.stringify(res.data.user));
        return loadStore();
      })
      .catch(() => {
        localStorage.removeItem("auth_token");
        localStorage.removeItem("auth_user");
        setUser(null);
      })
      .finally(() => setLoading(false));
  }, [loadStore]);

  const doLogin = async (email, password) => {
    const res = await api.login({ email, password });
    localStorage.setItem("auth_token", res.data.token);
    localStorage.setItem("auth_user", JSON.stringify(res.data.user));
    setUser(res.data.user);
    await loadStore();
    return res.data;
  };

  const doRegister = async (payload) => {
    const res = await api.registerAccount(payload);
    localStorage.setItem("auth_token", res.data.token);
    localStorage.setItem("auth_user", JSON.stringify(res.data.user));
    setUser(res.data.user);
    setStore(res.data.store);
    return res.data;
  };

  const doLogout = () => {
    localStorage.removeItem("auth_token");
    localStorage.removeItem("auth_user");
    setUser(null);
    setStore(null);
    window.location.href = "/login";
  };

  return (
    <AuthContext.Provider
      value={{ user, store, setStore, loading, login: doLogin, register: doRegister, logout: doLogout, reloadStore: loadStore }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
