import React from "react";
import { cn } from "@/lib/utils";
import { Card } from "./card";

interface MetricCardProps {
  label: string;
  value: string | number;
  hint?: string;
  icon?: React.ReactNode;
  variant?: "default" | "liquid" | "translucent" | "inset" | "elevated";
  accent?: "teal" | "aqua" | "navy" | "sage" | "gold" | "neutral";
  className?: string;
}

export const MetricCard: React.FC<MetricCardProps> = ({
  label,
  value,
  hint,
  icon,
  variant = "default",
  accent = "neutral",
  className,
}) => {
  const accentBorder =
    accent === "teal" || accent === "sage"
      ? "border-l-4 border-l-[#167D8D]"
      : accent === "aqua" || accent === "gold"
      ? "border-l-4 border-l-[#B9E4E8]"
      : accent === "navy"
      ? "border-l-4 border-l-[#071B2B]"
      : "";

  return (
    <Card
      variant={variant}
      className={cn(
        "p-5 sm:p-6 transition-all duration-200 hover:shadow-md",
        accentBorder,
        className
      )}
    >
      <div className="flex items-center justify-between gap-3">
        <span className="text-xs font-mono uppercase tracking-wider text-[#436B84] dark:text-[#7FAABF] font-medium">
          {label}
        </span>
        {icon && (
          <div className="p-2.5 rounded-lg bg-[#167D8D]/10 dark:bg-[#167D8D]/20 text-[#167D8D] dark:text-[#B9E4E8] shrink-0">
            {icon}
          </div>
        )}
      </div>
      <div className="mt-3 text-2xl sm:text-3xl font-bold font-mono tracking-tight text-[#071B2B] dark:text-[#EEEEEE]">
        {value}
      </div>
      {hint && (
        <div
          className="mt-2 text-xs font-sans text-[#436B84] dark:text-[#7FAABF] truncate"
          title={hint}
        >
          {hint}
        </div>
      )}
    </Card>
  );
};
