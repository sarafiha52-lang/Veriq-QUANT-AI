"use client";

import React from "react";
import { AlertTriangle, Inbox, Loader2 } from "lucide-react";
import { cn } from "@/lib/utils";
import { Card } from "./card";

interface StatePanelProps {
  title: string;
  description: string;
  action?: React.ReactNode;
  icon?: React.ReactNode;
  className?: string;
}

export const EmptyState: React.FC<StatePanelProps> = ({
  title,
  description,
  action,
  icon,
  className,
}) => (
  <Card variant="translucent" className={cn("p-8 text-center flex flex-col items-center justify-center", className)}>
    <div className="w-10 h-10 rounded-full bg-subtle border border-borderSubtle flex items-center justify-center text-mutedText mb-3">
      {icon || <Inbox className="w-5 h-5" />}
    </div>
    <h3 className="text-xs font-semibold text-primaryText">{title}</h3>
    <p className="text-[11px] text-mutedText max-w-md mt-1 leading-relaxed">{description}</p>
    {action && <div className="mt-4">{action}</div>}
  </Card>
);

export const LoadingState: React.FC<{ label?: string; className?: string }> = ({
  label = "Loading scientific data...",
  className,
}) => (
  <Card variant="translucent" className={cn("p-8 flex flex-col items-center justify-center gap-2.5", className)}>
    <Loader2 className="w-5 h-5 animate-spin text-[#526a4e] dark:text-[#8fa28a]" />
    <span className="text-[11px] font-mono text-mutedText">{label}</span>
  </Card>
);

export const ErrorState: React.FC<StatePanelProps> = ({
  title,
  description,
  action,
  className,
}) => (
  <Card variant="warning" className={cn("p-5 flex items-start gap-3", className)}>
    <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" />
    <div className="space-y-1 flex-1 min-w-0">
      <h3 className="text-xs font-semibold">{title}</h3>
      <p className="text-[11px] opacity-90 leading-relaxed">{description}</p>
      {action && <div className="pt-2">{action}</div>}
    </div>
  </Card>
);
