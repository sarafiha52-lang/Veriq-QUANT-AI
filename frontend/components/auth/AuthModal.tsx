"use client";

import React, { useState } from "react";
import { ShieldCheck, AlertCircle } from "lucide-react";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { useAuth } from "@/context/AuthContext";
import { useToast } from "@/components/ui/toast";

interface AuthModalProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

export const AuthModal: React.FC<AuthModalProps> = ({ open, onOpenChange }) => {
  const { login, register, status } = useAuth();
  const { pushToast } = useToast();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    const res =
      mode === "login"
        ? await login(email, password)
        : await register(email, password, fullName);
    setSubmitting(false);

    if (!res.ok) {
      setError(res.error || "Authentication request failed.");
      return;
    }

    pushToast(
      mode === "login" ? "Signed in to researcher workspace." : "Researcher account created.",
      "success"
    );
    onOpenChange(false);
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent>
        <DialogHeader>
          <div className="flex items-center gap-2">
            <div className="w-7 h-7 rounded-sm bg-[#526a4e] dark:bg-[#8fa28a] text-[#f7f4ed] dark:text-[#151914] flex items-center justify-center">
              <ShieldCheck className="w-4 h-4" />
            </div>
            <div>
              <DialogTitle>
                {mode === "login" ? "Researcher Sign In" : "Register Researcher Account"}
              </DialogTitle>
              <DialogDescription>
                Session tokens are isolated in HttpOnly cookies via Next.js BFF.
              </DialogDescription>
            </div>
          </div>
        </DialogHeader>

        {status === "db_unavailable" && (
          <div className="mb-3 rounded-sm surface-warning px-3 py-2 text-[11px] flex items-start gap-2">
            <AlertCircle className="w-3.5 h-3.5 shrink-0 mt-0.5" />
            <span>
              MongoDB is currently disconnected (`MONGODB_URI` not configured). Account login requires an active MongoDB instance.
            </span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-3">
          {mode === "register" && (
            <div className="space-y-1">
              <label className="text-[11px] font-mono text-secondaryText">Full Name</label>
              <input
                type="text"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                placeholder="Dr. Ada Lovelace"
                className="w-full h-8 px-2.5 text-xs rounded-sm bg-surface border border-borderStrong text-primaryText focus:outline-none focus:ring-2 focus:ring-[#8fa28a]"
              />
            </div>
          )}

          <div className="space-y-1">
            <label className="text-[11px] font-mono text-secondaryText">Researcher Email</label>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="researcher@institution.edu"
              className="w-full h-8 px-2.5 text-xs rounded-sm bg-surface border border-borderStrong text-primaryText focus:outline-none focus:ring-2 focus:ring-[#8fa28a]"
            />
          </div>

          <div className="space-y-1">
            <label className="text-[11px] font-mono text-secondaryText">Password</label>
            <input
              type="password"
              required
              minLength={8}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Minimum 8 characters"
              className="w-full h-8 px-2.5 text-xs rounded-sm bg-surface border border-borderStrong text-primaryText focus:outline-none focus:ring-2 focus:ring-[#8fa28a]"
            />
          </div>

          {error && (
            <div className="text-[11px] text-red-700 dark:text-red-300 bg-red-50 dark:bg-red-950/40 border border-red-200 dark:border-red-800/40 rounded-sm px-2.5 py-1.5">
              {error}
            </div>
          )}

          <div className="flex items-center justify-between pt-1">
            <button
              type="button"
              onClick={() => {
                setMode(mode === "login" ? "register" : "login");
                setError(null);
              }}
              className="text-[11px] text-secondaryText hover:text-primaryText underline underline-offset-2"
            >
              {mode === "login" ? "Need an account? Register" : "Already registered? Sign in"}
            </button>
            <Button type="submit" loading={submitting}>
              {mode === "login" ? "Sign In" : "Create Account"}
            </Button>
          </div>
        </form>
      </DialogContent>
    </Dialog>
  );
};
