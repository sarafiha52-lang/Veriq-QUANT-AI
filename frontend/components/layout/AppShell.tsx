"use client";

import React, { useState } from "react";
import { TopHeader } from "./TopHeader";
import { Sidebar } from "./Sidebar";
import { TelemetryFooter } from "./TelemetryFooter";

export const AppShell: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [mobileNavOpen, setMobileNavOpen] = useState(false);

  return (
    <div className="min-h-screen flex flex-col qv-ambient-backdrop text-primaryText antialiased overflow-x-hidden">
      {/* 1. Liquid Translucent Top Navigation */}
      <TopHeader onOpenMobileNav={() => setMobileNavOpen(true)} />

      {/* 2. Middle Operational Workbench Body */}
      <div className="flex-1 flex min-w-0">
        {/* Desktop Collapsible Rail + Mobile Drawer */}
        <Sidebar
          mobileOpen={mobileNavOpen}
          onCloseMobile={() => setMobileNavOpen(false)}
        />

        {/* Dynamic Scientific Workstation Canvas */}
        <main className="flex-1 min-w-0 overflow-y-auto p-3.5 sm:p-6 lg:p-7">
          <div className="max-w-7xl mx-auto space-y-5">
            {children}
          </div>
        </main>
      </div>

      {/* 3. Bottom Hardware Telemetry Strip */}
      <TelemetryFooter />
    </div>
  );
};
