"use client";

import React from "react";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { cn } from "@/lib/utils";

interface BreadcrumbItem {
  label: string;
  href?: string;
}

interface PageHeaderProps {
  title: string;
  subtitle?: string;
  breadcrumbs?: BreadcrumbItem[];
  badges?: React.ReactNode;
  actions?: React.ReactNode;
  className?: string;
}

export const PageHeader: React.FC<PageHeaderProps> = ({
  title,
  subtitle,
  breadcrumbs,
  badges,
  actions,
  className,
}) => {
  return (
    <div
      className={cn(
        "rounded-2xl bg-white/70 dark:bg-[#0C253B]/70 backdrop-blur-md border border-[#D5DFE6] dark:border-[#143954] px-6 py-5 sm:px-8 sm:py-6 flex flex-col lg:flex-row lg:items-center justify-between gap-4 shadow-sm",
        className
      )}
    >
      <div className="space-y-2 min-w-0">
        {breadcrumbs && breadcrumbs.length > 0 && (
          <nav aria-label="Breadcrumb" className="flex items-center gap-1.5 text-xs font-mono text-[#436B84] dark:text-[#7FAABF]">
            {breadcrumbs.map((bc, idx) => (
              <React.Fragment key={idx}>
                {idx > 0 && <ChevronRight className="w-3.5 h-3.5 opacity-60 shrink-0 text-[#167D8D]" />}
                {bc.href ? (
                  <Link href={bc.href} className="hover:text-[#167D8D] dark:hover:text-[#B9E4E8] transition-colors">
                    {bc.label}
                  </Link>
                ) : (
                  <span className="text-[#071B2B] dark:text-[#EEEEEE] font-medium">{bc.label}</span>
                )}
              </React.Fragment>
            ))}
          </nav>
        )}

        <div className="flex flex-wrap items-center gap-3">
          <h1 className="text-2xl sm:text-3xl font-bold tracking-tight text-[#071B2B] dark:text-[#EEEEEE]">
            {title}
          </h1>
          {badges}
        </div>

        {subtitle && (
          <p className="text-sm font-sans text-[#436B84] dark:text-[#7FAABF] leading-relaxed max-w-3xl">
            {subtitle}
          </p>
        )}
      </div>

      {actions && (
        <div className="flex flex-wrap items-center gap-3 shrink-0">
          {actions}
        </div>
      )}
    </div>
  );
};
