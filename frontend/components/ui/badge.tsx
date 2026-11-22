import * as React from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const badgeVariants = cva(
  "inline-flex items-center gap-1 rounded-md border px-2 py-0.5 text-[11px] font-medium transition-colors select-none",
  {
    variants: {
      variant: {
        default:
          "border-[#D5DFE6] dark:border-[#143954] bg-[#F8FAFC] dark:bg-[#0C253B] text-[#1C3D52] dark:text-[#B9E4E8]",
        neutral:
          "border-[#B9E4E8] bg-white dark:bg-[#071B2B] text-[#071B2B] dark:text-[#EEEEEE]",
        teal:
          "border-[#167D8D]/40 bg-[#167D8D]/15 text-[#167D8D] dark:text-[#B9E4E8]",
        aqua:
          "border-[#B9E4E8]/60 bg-[#B9E4E8]/20 text-[#071B2B] dark:text-[#B9E4E8]",
        navy:
          "border-[#071B2B] bg-[#071B2B] text-white",
        sage:
          "border-[#167D8D]/40 bg-[#167D8D]/15 text-[#167D8D] dark:text-[#B9E4E8]",
        gold:
          "border-[#B9E4E8]/60 bg-[#B9E4E8]/25 text-[#071B2B] dark:text-[#B9E4E8]",
        success:
          "border-[#167D8D]/40 bg-[#167D8D]/15 text-[#167D8D] dark:text-[#B9E4E8]",
        warning:
          "border-amber-300 dark:border-amber-700/50 bg-amber-50 dark:bg-amber-950/40 text-amber-800 dark:text-amber-300",
        danger:
          "border-rose-300 dark:border-rose-800/50 bg-rose-50 dark:bg-rose-950/40 text-rose-700 dark:text-rose-300",
        info:
          "border-[#B9E4E8] bg-[#E0F2FE] dark:bg-[#0C253B] text-[#075985] dark:text-[#B9E4E8]",
        mono:
          "border-[#D5DFE6] dark:border-[#143954] bg-[#F8FAFC] dark:bg-[#0C253B] font-mono text-[#436B84] dark:text-[#7FAABF] text-[10px]",
      },
    },
    defaultVariants: {
      variant: "default",
    },
  }
);

export interface BadgeProps
  extends React.HTMLAttributes<HTMLDivElement>,
    VariantProps<typeof badgeVariants> {
  dot?: boolean;
  dotColor?: "teal" | "aqua" | "amber" | "rose" | "emerald" | "blue" | "sage" | "gold";
}

function Badge({ className, variant, dot = false, dotColor, children, ...props }: BadgeProps) {
  const dotClasses = {
    teal: "bg-[#167D8D]",
    aqua: "bg-[#B9E4E8]",
    emerald: "bg-[#167D8D]",
    sage: "bg-[#167D8D]",
    gold: "bg-[#B9E4E8]",
    amber: "bg-amber-500",
    rose: "bg-rose-500",
    blue: "bg-[#167D8D]",
  };

  return (
    <div className={cn(badgeVariants({ variant }), className)} {...props}>
      {dot && (
        <span
          className={cn(
            "h-1.5 w-1.5 rounded-full shrink-0",
            dotColor ? dotClasses[dotColor] : "bg-current"
          )}
        />
      )}
      {children}
    </div>
  );
}

export { Badge, badgeVariants };
