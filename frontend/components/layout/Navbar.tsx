"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { Atom, ShieldCheck, Activity, Terminal } from "lucide-react";

export const Navbar: React.FC = () => {
  const [backendStatus, setBackendStatus] = useState<"checking" | "online" | "offline">("checking");
  const [backendDevice, setBackendDevice] = useState<string>("CPU");

  useEffect(() => {
    const checkHealth = async () => {
      try {
        const res = await fetch("/api/health");
        if (res.ok) {
          const data = await res.json();
          setBackendStatus("online");
          setBackendDevice(data.hardware?.device?.toUpperCase() || "CPU");
        } else {
          setBackendStatus("offline");
        }
      } catch (e) {
        setBackendStatus("offline");
      }
    };
    checkHealth();
    const interval = setInterval(checkHealth, 30000);
    return () => clearInterval(interval);
  }, []);

  return (
    <header className="border-b border-[#1F2937] bg-[#0B0F17]/90 backdrop-blur sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <div className="w-9 h-9 rounded-md bg-gradient-to-br from-sky-500 to-indigo-600 flex items-center justify-center shadow-lg shadow-sky-500/20">
            <Atom className="w-5 h-5 text-white" />
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <span className="font-bold text-base tracking-wider text-slate-100">
                Q-VERITAS
              </span>
              <span className="text-[10px] font-mono uppercase bg-slate-800 text-slate-400 px-1.5 py-0.5 rounded border border-slate-700">
                Research v1.0
              </span>
            </div>
            <p className="text-[11px] text-slate-400 font-sans">
              Hybrid Classical-Quantum Media Authentication
            </p>
          </div>
        </div>

        <nav className="hidden md:flex items-center space-x-6 text-sm font-medium text-slate-400">
          <Link href="/" className="hover:text-slate-200 transition-colors">
            Overview
          </Link>
          <Link href="/analyze" className="text-sky-400 hover:text-sky-300 transition-colors">
            Media Analysis
          </Link>
          <a
            href="http://localhost:8000/docs"
            target="_blank"
            rel="noreferrer"
            className="hover:text-slate-200 transition-colors flex items-center gap-1"
          >
            <Terminal className="w-3.5 h-3.5" />
            API Docs
          </a>
        </nav>

        <div className="flex items-center space-x-3">
          <div className="flex items-center space-x-2 font-mono text-xs bg-[#111827] border border-[#1F2937] px-3 py-1.5 rounded-full">
            <span
              className={`w-2 h-2 rounded-full ${
                backendStatus === "online"
                  ? "bg-emerald-400 animate-pulse"
                  : backendStatus === "checking"
                  ? "bg-amber-400"
                  : "bg-rose-500"
              }`}
            />
            <span className="text-slate-300">
              {backendStatus === "online" ? `SIMULATOR: ONLINE (${backendDevice})` : "BACKEND: STANDBY"}
            </span>
          </div>
        </div>
      </div>
    </header>
  );
};
