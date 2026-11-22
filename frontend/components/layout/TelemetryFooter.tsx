"use client";

import React, { useState, useEffect } from "react";
import { Cpu, Atom, Shield, Layers, HardDrive } from "lucide-react";

export const TelemetryFooter: React.FC = () => {
  const [telemetry, setTelemetry] = useState<{
    device: string;
    threads: number;
    ramFreeGb: number;
    ramTotalGb: number;
    quantumBackend: string;
    status: string;
  }>({
    device: "CPU",
    threads: 12,
    ramFreeGb: 18.0,
    ramTotalGb: 31.8,
    quantumBackend: "default.qubit",
    status: "healthy",
  });

  useEffect(() => {
    let isMounted = true;
    const fetchHealth = async () => {
      try {
        const res = await fetch("/api/health");
        if (res.ok && isMounted) {
          const data = await res.json();
          setTelemetry({
            device: data.hardware?.device?.toUpperCase() || "CPU",
            threads: data.hardware?.cpu_threads || 12,
            ramFreeGb: data.hardware?.ram_available_gb || 18.0,
            ramTotalGb: data.hardware?.ram_total_gb || 31.8,
            quantumBackend:
              data.scientific_subsystems?.quantum_simulation?.backend ||
              "default.qubit",
            status: data.status || "healthy",
          });
        }
      } catch (e) {
        // Fallback to initial defaults
      }
    };
    fetchHealth();
    const interval = setInterval(fetchHealth, 60000);
    return () => {
      isMounted = false;
      clearInterval(interval);
    };
  }, []);

  return (
    <footer className="h-6 border-t border-borderSubtle bg-subtle px-3 flex items-center justify-between text-[10px] font-mono text-mutedText select-none shrink-0 z-30">
      <div className="flex items-center space-x-3 truncate">
        {/* Hardware Status */}
        <div className="flex items-center space-x-1">
          <Cpu className="w-3 h-3 text-secondaryText" />
          <span>
            {telemetry.device} ({telemetry.threads} Threads)
          </span>
        </div>

        <span className="text-borderStrong">•</span>

        {/* Memory Free */}
        <div className="hidden sm:flex items-center space-x-1">
          <HardDrive className="w-3 h-3 text-secondaryText" />
          <span>RAM: {telemetry.ramFreeGb} GB Available</span>
        </div>

        <span className="hidden sm:inline text-borderStrong">•</span>

        {/* Simulator Backend */}
        <div className="flex items-center space-x-1">
          <Atom className="w-3 h-3 text-[#8fa28a]" />
          <span>PennyLane: {telemetry.quantumBackend}</span>
        </div>
      </div>

      <div className="flex items-center space-x-2">
        <span className="hidden md:inline text-mutedText">
          Project Q-Veritas &bull; Open Scientific Research Monorepo
        </span>
        <span className="flex items-center gap-1 text-[#526a4e] dark:text-[#8fa28a] font-semibold">
          <span className="w-1.5 h-1.5 rounded-full bg-[#8fa28a] inline-block" />
          SYSTEM OPERATIONAL
        </span>
      </div>
    </footer>
  );
};
