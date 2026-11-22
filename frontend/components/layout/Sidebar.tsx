"use client";

import React, { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  FileImage,
  Video,
  Clock,
  Atom,
  Scale,
  FlaskConical,
  Database,
  Cpu,
  FileText,
  Settings,
  ChevronLeft,
  ChevronRight,
  ShieldCheck,
  X,
  Sparkles,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";

interface NavItem {
  label: string;
  href: string;
  icon: React.ElementType;
}

const navSections: { section: string; items: NavItem[] }[] = [
  {
    section: "OVERVIEW",
    items: [
      { label: "Dashboard", href: "/", icon: LayoutDashboard },
    ],
  },
  {
    section: "FORENSICS",
    items: [
      { label: "Image Forensics", href: "/analyze", icon: FileImage },
      { label: "Video Forensics", href: "/analyze/video", icon: Video },
      { label: "Analysis History", href: "/history", icon: Clock },
    ],
  },
  {
    section: "QUANTUM LAB",
    items: [
      { label: "Quantum Workstation", href: "/quantum", icon: Atom },
      { label: "Model Comparison", href: "/comparison", icon: Scale },
      { label: "Experiments", href: "/experiments", icon: FlaskConical },
    ],
  },
  {
    section: "RESEARCH DATA",
    items: [
      { label: "Datasets", href: "/datasets", icon: Database },
      { label: "Model Registry", href: "/models", icon: Cpu },
      { label: "Research Reports", href: "/report/sample", icon: FileText },
    ],
  },
  {
    section: "PREFERENCES",
    items: [
      { label: "Settings", href: "/settings", icon: Settings },
    ],
  },
];

interface SidebarProps {
  mobileOpen?: boolean;
  onCloseMobile?: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ mobileOpen = false, onCloseMobile }) => {
  const pathname = usePathname();
  const [collapsed, setCollapsed] = useState(false);

  const isActive = (href: string) => {
    if (href === "/") return pathname === "/";
    if (href === "/analyze") return pathname === "/analyze" || pathname === "/analyze/image";
    return pathname.startsWith(href);
  };

  const renderNavBody = (isMobile: boolean) => (
    <div className="flex flex-col justify-between h-full bg-[#071B2B] text-[#EEEEEE]">
      <div className="flex-1 overflow-y-auto py-5 px-3.5 space-y-6">
        {/* Top Brand Header */}
        <div className="px-2 pb-4 border-b border-[#B9E4E8]/15 flex items-center justify-between">
          <Link
            href="/"
            onClick={isMobile ? onCloseMobile : undefined}
            className="flex items-center gap-3.5 group cursor-pointer"
          >
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-[#167D8D] to-[#071B2B] p-0.5 shadow-md shadow-[#167D8D]/30 border border-[#B9E4E8]/40 shrink-0 flex items-center justify-center">
              <div className="w-full h-full rounded-[10px] bg-[#071B2B]/70 flex items-center justify-center backdrop-blur-xs">
                <Atom className="w-5 h-5 text-[#B9E4E8] group-hover:rotate-45 transition-transform duration-300" />
              </div>
            </div>
            {(!collapsed || isMobile) && (
              <div className="min-w-0">
                <div className="flex items-center gap-1.5">
                  <span className="font-bold text-sm tracking-widest text-white group-hover:text-[#B9E4E8] transition-colors leading-none font-mono">
                    Q-VERITAS
                  </span>
                  <span className="w-1.5 h-1.5 rounded-full bg-[#167D8D] animate-pulse" />
                </div>
                <div className="text-[11px] font-sans text-[#B9E4E8]/70 truncate mt-1">
                  Quantum Media Forensics
                </div>
              </div>
            )}
          </Link>

          {isMobile && (
            <button
              onClick={onCloseMobile}
              aria-label="Close navigation menu"
              className="p-1.5 rounded-md text-[#B9E4E8]/80 hover:text-white hover:bg-white/10"
            >
              <X className="w-5 h-5" />
            </button>
          )}
        </div>

        {/* Navigation Sections */}
        {navSections.map((sec) => (
          <div key={sec.section} className="space-y-1.5">
            {(!collapsed || isMobile) && (
              <h4 className="px-3 text-[11px] font-mono font-bold uppercase tracking-wider text-[#B9E4E8]/50">
                {sec.section}
              </h4>
            )}
            <nav aria-label={sec.section} className="space-y-1">
              {sec.items.map((item) => {
                const Icon = item.icon;
                const active = isActive(item.href);
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    onClick={isMobile ? onCloseMobile : undefined}
                    title={collapsed && !isMobile ? item.label : undefined}
                    className={cn(
                      "flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-all duration-200 group relative cursor-pointer",
                      active
                        ? "bg-[#167D8D] text-white font-semibold shadow-lg shadow-[#167D8D]/25 border-l-4 border-l-[#B9E4E8]"
                        : "text-[#EEEEEE]/80 hover:bg-white/10 hover:text-white border-l-4 border-l-transparent"
                    )}
                  >
                    <Icon
                      className={cn(
                        "w-5 h-5 shrink-0 transition-transform duration-200 group-hover:scale-105",
                        active
                          ? "text-[#B9E4E8]"
                          : "text-[#B9E4E8]/60 group-hover:text-[#B9E4E8]"
                      )}
                    />
                    {(!collapsed || isMobile) && (
                      <span className="truncate flex-1 text-[13.5px] tracking-wide">
                        {item.label}
                      </span>
                    )}
                    {active && (!collapsed || isMobile) && (
                      <span className="w-1.5 h-1.5 rounded-full bg-[#B9E4E8] shadow-xs shadow-[#B9E4E8]" />
                    )}
                  </Link>
                );
              })}
            </nav>
          </div>
        ))}
      </div>

      {/* Bottom Academic Integrity & Collapse Control */}
      <div className="p-3.5 border-t border-[#B9E4E8]/15 space-y-3 bg-[#051522]">
        {(!collapsed || isMobile) && (
          <div className="px-3 py-2.5 rounded-lg bg-[#071B2B] border border-[#B9E4E8]/20 flex items-center gap-2.5 shadow-inner">
            <div className="w-7 h-7 rounded-md bg-[#167D8D]/30 border border-[#167D8D]/50 flex items-center justify-center shrink-0">
              <ShieldCheck className="w-4 h-4 text-[#B9E4E8]" />
            </div>
            <div className="min-w-0">
              <div className="text-[11.5px] font-semibold text-white truncate flex items-center gap-1.5">
                Academic Station
                <Sparkles className="w-3 h-3 text-[#B9E4E8]" />
              </div>
              <div className="text-[10px] font-mono text-[#B9E4E8]/70 truncate">
                Statevector & Aer SIM
              </div>
            </div>
          </div>
        )}

        {!isMobile && (
          <Button
            variant="ghost"
            size="sm"
            onClick={() => setCollapsed((c) => !c)}
            className="w-full justify-center h-8 text-[#B9E4E8]/70 hover:text-white hover:bg-white/10"
            aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
          >
            {collapsed ? (
              <ChevronRight className="w-5 h-5" />
            ) : (
              <span className="flex items-center gap-2 text-xs font-mono">
                <ChevronLeft className="w-4 h-4" /> Collapse Sidebar
              </span>
            )}
          </Button>
        )}
      </div>
    </div>
  );

  return (
    <>
      {/* Desktop Fixed Refined Sidebar (270px wide, Deep Navy) */}
      <aside
        className={cn(
          "hidden md:flex flex-col border-r border-[#B9E4E8]/15 transition-all duration-200 select-none h-screen sticky top-0 z-30 shrink-0 shadow-xl",
          collapsed ? "w-16" : "w-[270px]"
        )}
      >
        {renderNavBody(false)}
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 md:hidden flex">
          <div
            className="fixed inset-0 bg-[#071B2B]/70 backdrop-blur-sm"
            onClick={onCloseMobile}
            aria-hidden="true"
          />
          <aside className="relative w-[280px] max-w-[85vw] h-full border-r border-[#B9E4E8]/20 z-10 flex flex-col shadow-2xl">
            {renderNavBody(true)}
          </aside>
        </div>
      )}
    </>
  );
};
