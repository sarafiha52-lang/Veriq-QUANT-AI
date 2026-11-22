"use client";

import React, { createContext, useCallback, useContext, useEffect, useState } from "react";

export interface ResearcherUser {
  user_id: string;
  email: string;
  full_name: string;
  role: "researcher" | "admin";
  is_active: boolean;
  created_at: string;
  last_login?: string | null;
}

type AuthStatus = "loading" | "authenticated" | "unauthenticated" | "db_unavailable";

interface AuthContextType {
  user: ResearcherUser | null;
  status: AuthStatus;
  refreshUser: () => Promise<void>;
  login: (email: string, password: string) => Promise<{ ok: boolean; error?: string }>;
  register: (email: string, password: string, fullName: string) => Promise<{ ok: boolean; error?: string }>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<ResearcherUser | null>(null);
  const [status, setStatus] = useState<AuthStatus>("loading");

  const refreshUser = useCallback(async () => {
    try {
      const res = await fetch("/api/auth/me", { cache: "no-store" });
      if (res.ok) {
        const data = await res.json();
        setUser(data);
        setStatus("authenticated");
      } else if (res.status === 503) {
        setUser(null);
        setStatus("db_unavailable");
      } else {
        setUser(null);
        setStatus("unauthenticated");
      }
    } catch {
      setUser(null);
      setStatus("db_unavailable");
    }
  }, []);

  useEffect(() => {
    refreshUser();
  }, [refreshUser]);

  const login = async (email: string, password: string) => {
    try {
      const res = await fetch("/api/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        return { ok: false, error: data.detail || "Authentication failed." };
      }
      setUser(data.user);
      setStatus("authenticated");
      return { ok: true };
    } catch {
      return { ok: false, error: "Network error reaching authentication service." };
    }
  };

  const register = async (email: string, password: string, fullName: string) => {
    try {
      const res = await fetch("/api/auth/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password, full_name: fullName }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        return { ok: false, error: data.detail || "Registration failed." };
      }
      setUser(data.user);
      setStatus("authenticated");
      return { ok: true };
    } catch {
      return { ok: false, error: "Network error reaching registration service." };
    }
  };

  const logout = async () => {
    await fetch("/api/auth/me", { method: "DELETE" }).catch(() => {});
    setUser(null);
    setStatus("unauthenticated");
  };

  return (
    <AuthContext.Provider value={{ user, status, refreshUser, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = (): AuthContextType => {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
};
