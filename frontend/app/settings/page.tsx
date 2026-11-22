"use client";

import React, { useEffect, useState } from "react";
import {
  ShieldCheck,
  Database,
  Atom,
  Sun,
  Moon,
  UserCircle2,
  LogOut,
  LogIn,
  Lock,
  ServerOff,
} from "lucide-react";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { PageHeader } from "@/components/ui/page-header";
import { useTheme } from "@/context/ThemeContext";
import { useAuth } from "@/context/AuthContext";
import { AuthModal } from "@/components/auth/AuthModal";
import { useToast } from "@/components/ui/toast";

export default function SettingsPage() {
  const { resolvedTheme, toggleTheme } = useTheme();
  const { user, status: authStatus, logout } = useAuth();
  const { pushToast } = useToast();

  const [health, setHealth] = useState<any>(null);
  const [authModalOpen, setAuthModalOpen] = useState(false);

  useEffect(() => {
    fetch("/api/health", { cache: "no-store" })
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => d && setHealth(d))
      .catch(() => {});
  }, []);

  const dbConnected = Boolean(health?.database?.connected);
  const dbState = health?.database?.state || "disconnected";

  return (
    <div className="space-y-5">
      <PageHeader
        title="Settings & Researcher Profile"
        subtitle="Account session management, theme preferences, security posture, and quantum/database status."
        breadcrumbs={[{ label: "Overview", href: "/" }, { label: "Settings" }]}
        badges={
          <Badge variant={dbConnected ? "sage" : "warning"}>
            DB: {dbState.toUpperCase()}
          </Badge>
        }
      />

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* 1. Researcher Profile & Session */}
        <Card variant="liquid">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <UserCircle2 className="w-4 h-4 text-[#526a4e] dark:text-[#8fa28a]" />
              Researcher Account & Session
            </CardTitle>
            <CardDescription>
              Authenticated via Next.js BFF HttpOnly cookies and FastAPI JWTs.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-3 text-xs">
            {authStatus === "authenticated" && user ? (
              <>
                <div className="grid grid-cols-2 gap-2.5 font-mono text-[11px]">
                  <div className="p-2.5 rounded-sm surface-solid">
                    <span className="text-mutedText text-[10px]">Email</span>
                    <p className="font-semibold text-primaryText mt-0.5 truncate">{user.email}</p>
                  </div>
                  <div className="p-2.5 rounded-sm surface-solid">
                    <span className="text-mutedText text-[10px]">Role</span>
                    <p className="font-semibold text-primaryText mt-0.5 uppercase">{user.role}</p>
                  </div>
                  <div className="p-2.5 rounded-sm surface-solid">
                    <span className="text-mutedText text-[10px]">Full Name</span>
                    <p className="font-semibold text-primaryText mt-0.5 truncate">
                      {user.full_name || "Not specified"}
                    </p>
                  </div>
                  <div className="p-2.5 rounded-sm surface-solid">
                    <span className="text-mutedText text-[10px]">User ID</span>
                    <p className="font-semibold text-primaryText mt-0.5 truncate">{user.user_id}</p>
                  </div>
                </div>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={async () => {
                    await logout();
                    pushToast("Session revoked and signed out.", "info");
                  }}
                  className="gap-1.5"
                >
                  <LogOut className="w-3.5 h-3.5" />
                  <span>Sign Out & Revoke Token</span>
                </Button>
              </>
            ) : (
              <div className="space-y-3">
                <p className="text-secondaryText leading-relaxed">
                  {authStatus === "db_unavailable"
                    ? "MongoDB is currently disconnected, so researcher account authentication is offline. Configure MONGODB_URI in .env to enable persistent user sessions."
                    : "You are not signed in. Sign in or register a researcher account to persist analyses under your profile."}
                </p>
                <Button size="sm" onClick={() => setAuthModalOpen(true)} className="gap-1.5">
                  <LogIn className="w-3.5 h-3.5" />
                  <span>Sign In / Register</span>
                </Button>
              </div>
            )}
          </CardContent>
        </Card>

        {/* 2. Theme & Appearance */}
        <Card variant="default">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              {resolvedTheme === "dark" ? (
                <Moon className="w-4 h-4 text-[#c8a96b]" />
              ) : (
                <Sun className="w-4 h-4 text-[#526a4e]" />
              )}
              Appearance & Liquid Surface Theme
            </CardTitle>
            <CardDescription>
              Official Q-Veritas palette: Sage (#8FA28A), Warm Ivory (#F7F4ED), Deep Forest (#151914), Muted Gold (#C8A96B).
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-3 text-xs">
            <div className="flex items-center justify-between p-3 rounded-sm surface-inset">
              <div>
                <div className="font-semibold text-primaryText">
                  Active Theme: {resolvedTheme === "dark" ? "Deep Forest (Dark)" : "Warm Ivory (Light)"}
                </div>
                <div className="text-[11px] text-mutedText">
                  Automatically respects prefers-reduced-motion accessibility settings.
                </div>
              </div>
              <Button variant="outline" size="sm" onClick={toggleTheme} className="gap-1.5">
                {resolvedTheme === "dark" ? <Sun className="w-3.5 h-3.5" /> : <Moon className="w-3.5 h-3.5" />}
                <span>Switch Theme</span>
              </Button>
            </div>
          </CardContent>
        </Card>

        {/* 3. Security & API Isolation Status (Zero Secrets Exposed) */}
        <Card variant="default">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <ShieldCheck className="w-4 h-4 text-[#526a4e] dark:text-[#8fa28a]" />
              Security & BFF Isolation
            </CardTitle>
            <CardDescription>
              Secrets and API keys remain strictly server-side inside Next.js BFF routes.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-2 text-[11px] font-mono">
            <div className="flex items-center justify-between p-2 rounded-sm surface-inset">
              <span className="text-mutedText flex items-center gap-1.5">
                <Lock className="w-3 h-3" /> API Key Injection
              </span>
              <Badge variant="sage">BFF SERVER-SIDE ONLY</Badge>
            </div>
            <div className="flex items-center justify-between p-2 rounded-sm surface-inset">
              <span className="text-mutedText">Session Cookie Policy</span>
              <Badge variant="sage">HttpOnly • SameSite=Lax</Badge>
            </div>
            <div className="flex items-center justify-between p-2 rounded-sm surface-inset">
              <span className="text-mutedText">CSRF Protection</span>
              <Badge variant="sage">Origin / Referer Verified</Badge>
            </div>
          </CardContent>
        </Card>

        {/* 4. Database & Quantum Provider Configuration */}
        <Card variant="default">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Database className="w-4 h-4 text-[#526a4e] dark:text-[#8fa28a]" />
              Database & Quantum Backends
            </CardTitle>
            <CardDescription>Live subsystem connectivity reported by `/api/v1/health`</CardDescription>
          </CardHeader>
          <CardContent className="space-y-2 text-[11px] font-mono">
            <div className="flex items-center justify-between p-2 rounded-sm surface-inset">
              <span className="text-mutedText">MongoDB (Motor + Beanie)</span>
              <Badge variant={dbConnected ? "sage" : "warning"}>
                {dbState.toUpperCase()}
              </Badge>
            </div>
            <div className="flex items-center justify-between p-2 rounded-sm surface-inset">
              <span className="text-mutedText flex items-center gap-1.5">
                <Atom className="w-3 h-3" /> PennyLane Simulator
              </span>
              <Badge variant="sage">
                {health?.scientific_subsystems?.quantum_simulation?.backend || "default.qubit"}
              </Badge>
            </div>
            <div className="flex items-center justify-between p-2 rounded-sm surface-inset">
              <span className="text-mutedText flex items-center gap-1.5">
                <ServerOff className="w-3 h-3" /> Real QPU Hardware
              </span>
              <Badge variant="warning">NOT CONFIGURED</Badge>
            </div>
          </CardContent>
        </Card>
      </div>

      <AuthModal open={authModalOpen} onOpenChange={setAuthModalOpen} />
    </div>
  );
}
