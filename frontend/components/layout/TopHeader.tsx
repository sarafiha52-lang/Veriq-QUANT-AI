"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Sun,
  Moon,
  Plus,
  Menu,
  Database,
  UserCircle2,
  LogOut,
  LogIn,
  Search,
  Command,
  Cpu,
  Layers,
} from "lucide-react";
import { useTheme } from "@/context/ThemeContext";
import { useAuth } from "@/context/AuthContext";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { AuthModal } from "@/components/auth/AuthModal";
import { useToast } from "@/components/ui/toast";

interface TopHeaderProps {
  onOpenMobileNav?: () => void;
}

export const TopHeader: React.FC<TopHeaderProps> = ({ onOpenMobileNav }) => {
  const { resolvedTheme, toggleTheme } = useTheme();
  const { user, status: authStatus, logout } = useAuth();
  const { pushToast } = useToast();
  const pathname = usePathname();

  const [backendStatus, setBackendStatus] = useState<"checking" | "online" | "offline">("checking");
  const [dbState, setDbState] = useState<"connected" | "disconnected" | "unavailable">("disconnected");
  const [device, setDevice] = useState<string>("CPU");
  const [authModalOpen, setAuthModalOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");

  useEffect(() => {
    let isMounted = true;
    const checkHealth = async () => {
      try {
        const res = await fetch("/api/health", { cache: "no-store" });
        if (res.ok && isMounted) {
          const data = await res.json();
          setBackendStatus("online");
          setDevice(data.hardware?.device?.toUpperCase() || "CPU");
          setDbState(data.database?.state || (data.database?.connected ? "connected" : "disconnected"));
        } else if (isMounted) {
          setBackendStatus("offline");
        }
      } catch {
        if (isMounted) setBackendStatus("offline");
      }
    };
    checkHealth();
    const interval = setInterval(checkHealth, 30000);
    return () => {
      isMounted = false;
      clearInterval(interval);
    };
  }, []);

  const getBreadcrumb = () => {
    if (pathname === "/") return { title: "Overview", group: "Dashboard" };
    if (pathname.startsWith("/analyze/video")) return { title: "Video Forensics", group: "Forensics" };
    if (pathname.startsWith("/analyze")) return { title: "Image Forensics", group: "Forensics" };
    if (pathname.startsWith("/history")) return { title: "Analysis History", group: "Forensics" };
    if (pathname.startsWith("/quantum")) return { title: "Quantum Workstation", group: "Quantum Lab" };
    if (pathname.startsWith("/comparison")) return { title: "Model Comparison", group: "Quantum Lab" };
    if (pathname.startsWith("/experiments")) return { title: "Experiments", group: "Quantum Lab" };
    if (pathname.startsWith("/datasets")) return { title: "Datasets", group: "Research Data" };
    if (pathname.startsWith("/models")) return { title: "Model Registry", group: "Research Data" };
    if (pathname.startsWith("/report")) return { title: "Research Reports", group: "Research Data" };
    if (pathname.startsWith("/settings")) return { title: "Settings", group: "Preferences" };
    return { title: pathname.replace("/", ""), group: "Workstation" };
  };

  const currentRoute = getBreadcrumb();

  const handleLogout = async () => {
    await logout();
    pushToast("Signed out of researcher session.", "info");
  };

  return (
    <>
      <header className="h-16 border-b border-[#D5DFE6] dark:border-[#143954] bg-[#FFFFFF]/85 dark:bg-[#071B2B]/90 backdrop-blur-md px-4 sm:px-6 flex items-center justify-between sticky top-0 z-40 select-none transition-colors">
        {/* Left: Mobile Nav Button + Breadcrumb */}
        <div className="flex items-center gap-3 min-w-0">
          <button
            onClick={onOpenMobileNav}
            aria-label="Open navigation menu"
            className="md:hidden p-2 rounded-lg text-[#071B2B] dark:text-[#EEEEEE] hover:bg-[#E2E8F0] dark:hover:bg-[#123049]"
          >
            <Menu className="w-5 h-5" />
          </button>

          <div className="flex items-center gap-2">
            <span className="text-xs font-mono font-semibold uppercase tracking-wider text-[#436B84] dark:text-[#7FAABF] hidden sm:inline">
              {currentRoute.group}
            </span>
            <span className="text-[#D5DFE6] dark:text-[#1D5076] text-sm hidden sm:inline">/</span>
            <span className="text-sm font-bold text-[#071B2B] dark:text-[#EEEEEE] truncate">
              {currentRoute.title}
            </span>
          </div>
        </div>

        {/* Center: Command Search Bar */}
        <div className="hidden lg:flex items-center flex-1 max-w-md mx-6">
          <div className="relative w-full">
            <Search className="w-4 h-4 text-[#436B84] dark:text-[#7FAABF] absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search forensics, circuits, datasets, reports..."
              className="w-full h-9 pl-9 pr-14 text-xs rounded-lg bg-[#F8FAFC] dark:bg-[#0C253B] border border-[#D5DFE6] dark:border-[#143954] text-[#071B2B] dark:text-[#EEEEEE] placeholder:text-[#436B84]/60 dark:placeholder:text-[#7FAABF]/60 focus:outline-hidden focus:border-[#167D8D] focus:ring-1 focus:ring-[#167D8D] transition-all"
            />
            <div className="absolute right-2 top-1/2 -translate-y-1/2 flex items-center gap-0.5 px-1.5 py-0.5 rounded-md bg-[#E2E8F0] dark:bg-[#123049] text-[10px] font-mono text-[#436B84] dark:text-[#B9E4E8] pointer-events-none border border-[#D5DFE6] dark:border-[#1D5076]/40">
              <Command className="w-3 h-3" />
              <span>K</span>
            </div>
          </div>
        </div>

        {/* Right: Quick Action, Telemetry Pills, Researcher Profile & Theme */}
        <div className="flex items-center gap-2 sm:gap-3 shrink-0">
          {pathname !== "/analyze" && (
            <Link href="/analyze" className="hidden sm:inline-block">
              <Button
                variant="default"
                size="sm"
                className="h-8 px-3 text-xs gap-1.5 bg-[#167D8D] hover:bg-[#11626F] text-white shadow-xs font-medium"
              >
                <Plus className="w-3.5 h-3.5" />
                <span>New Analysis</span>
              </Button>
            </Link>
          )}

          {/* Database State Pill */}
          <div
            title={`MongoDB State: ${dbState}`}
            className="hidden xl:flex items-center gap-1.5 text-xs font-mono px-2.5 py-1 rounded-lg bg-[#F8FAFC] dark:bg-[#0C253B] border border-[#D5DFE6] dark:border-[#143954]"
          >
            <Database className="w-3.5 h-3.5 text-[#167D8D]" />
            <span className="text-[#071B2B] dark:text-[#EEEEEE]">
              {dbState === "connected" ? "DB: LIVE" : dbState === "unavailable" ? "DB: OFFLINE" : "DB: DISCONNECTED"}
            </span>
            <span
              className={`w-2 h-2 rounded-full ${
                dbState === "connected" ? "bg-[#167D8D]" : "bg-amber-500"
              }`}
            />
          </div>

          {/* Quantum Hardware Telemetry Pill */}
          <div
            title={`Quantum Simulator: ${device} | QPU: Not Configured`}
            className="hidden md:flex items-center gap-2 text-xs font-mono px-2.5 py-1 rounded-lg bg-[#F8FAFC] dark:bg-[#0C253B] border border-[#D5DFE6] dark:border-[#143954]"
          >
            <Cpu className="w-3.5 h-3.5 text-[#167D8D]" />
            <span className="text-[#071B2B] dark:text-[#EEEEEE]">
              SIM: {backendStatus === "online" ? device : "OFFLINE"}
            </span>
            <span className="text-[#D5DFE6] dark:text-[#1D5076]">|</span>
            <span className="text-[#436B84] dark:text-[#7FAABF] text-[11px]">
              QPU: NONE
            </span>
            <span
              className={`w-2 h-2 rounded-full ${
                backendStatus === "online" ? "bg-[#167D8D]" : "bg-rose-500"
              }`}
            />
          </div>

          {/* Researcher Profile / Auth */}
          {authStatus === "authenticated" && user ? (
            <div className="flex items-center gap-1.5">
              <Link href="/settings">
                <Button
                  variant="outline"
                  size="sm"
                  className="h-8 px-2.5 text-xs gap-2 border-[#D5DFE6] dark:border-[#143954] bg-[#F8FAFC] dark:bg-[#0C253B] text-[#071B2B] dark:text-[#EEEEEE]"
                >
                  <UserCircle2 className="w-4 h-4 text-[#167D8D]" />
                  <span className="hidden sm:inline max-w-[120px] truncate font-medium">
                    {user.full_name || user.email}
                  </span>
                </Button>
              </Link>
              <Button
                variant="ghost"
                size="iconSm"
                onClick={handleLogout}
                aria-label="Sign out"
                title="Sign out"
                className="h-8 w-8 text-[#436B84] dark:text-[#7FAABF] hover:text-[#071B2B] dark:hover:text-white"
              >
                <LogOut className="w-4 h-4" />
              </Button>
            </div>
          ) : (
            <Button
              variant="outline"
              size="sm"
              onClick={() => setAuthModalOpen(true)}
              className="h-8 px-3 text-xs gap-1.5 border-[#D5DFE6] dark:border-[#143954] bg-[#F8FAFC] dark:bg-[#0C253B] text-[#071B2B] dark:text-[#EEEEEE] font-medium"
            >
              <LogIn className="w-3.5 h-3.5 text-[#167D8D]" />
              <span className="hidden sm:inline">Sign In</span>
            </Button>
          )}

          {/* Theme Switcher */}
          <Button
            variant="ghost"
            size="iconSm"
            onClick={toggleTheme}
            aria-label={`Switch to ${resolvedTheme === "dark" ? "light" : "dark"} theme`}
            title={`Switch to ${resolvedTheme === "dark" ? "light" : "dark"} theme`}
            className="h-8 w-8 text-[#071B2B] dark:text-[#EEEEEE] hover:bg-[#E2E8F0] dark:hover:bg-[#123049]"
          >
            {resolvedTheme === "dark" ? (
              <Sun className="w-4 h-4 text-[#B9E4E8]" />
            ) : (
              <Moon className="w-4 h-4 text-[#167D8D]" />
            )}
          </Button>
        </div>
      </header>

      <AuthModal open={authModalOpen} onOpenChange={setAuthModalOpen} />
    </>
  );
};
