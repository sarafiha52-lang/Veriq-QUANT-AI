"use client";

import * as React from "react";
import { Slot } from "@radix-ui/react-slot";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const buttonVariants = cva(
  "inline-flex items-center justify-center whitespace-nowrap rounded-lg text-xs font-medium transition-all duration-150 focus-visible:outline-hidden focus-visible:ring-2 focus-visible:ring-offset-1 disabled:pointer-events-none disabled:opacity-50 select-none cursor-pointer disabled:cursor-not-allowed",
  {
    variants: {
      variant: {
        default:
          "bg-[#167D8D] text-white hover:bg-[#11626F] dark:bg-[#167D8D] dark:text-white dark:hover:bg-[#2099AC] shadow-xs focus-visible:ring-[#167D8D]",
        teal:
          "bg-[#167D8D] text-white hover:bg-[#11626F] dark:bg-[#167D8D] dark:text-white dark:hover:bg-[#2099AC] shadow-xs focus-visible:ring-[#167D8D]",
        navy:
          "bg-[#071B2B] text-white hover:bg-[#0C253B] border border-[#B9E4E8]/20 shadow-xs focus-visible:ring-[#167D8D]",
        aqua:
          "bg-[#B9E4E8] text-[#071B2B] hover:bg-[#98D7DC] shadow-xs font-semibold focus-visible:ring-[#167D8D]",
        gold:
          "bg-[#B9E4E8] text-[#071B2B] hover:bg-[#98D7DC] shadow-xs font-semibold focus-visible:ring-[#167D8D]",
        secondary:
          "bg-[#F8FAFC] dark:bg-[#0C253B] text-[#071B2B] dark:text-[#EEEEEE] hover:bg-[#E2E8F0] dark:hover:bg-[#123049] border border-[#D5DFE6] dark:border-[#143954] focus-visible:ring-[#167D8D]",
        outline:
          "border border-[#D5DFE6] dark:border-[#143954] bg-[#FFFFFF] dark:bg-[#0C253B] text-[#071B2B] dark:text-[#EEEEEE] hover:bg-[#F8FAFC] dark:hover:bg-[#123049] hover:border-[#167D8D] focus-visible:ring-[#167D8D]",
        ghost:
          "text-[#436B84] dark:text-[#7FAABF] hover:bg-[#E2E8F0]/50 dark:hover:bg-[#123049]/50 hover:text-[#071B2B] dark:hover:text-[#EEEEEE] focus-visible:ring-[#167D8D]",
        danger:
          "bg-rose-600 text-white hover:bg-rose-700 shadow-xs focus-visible:ring-rose-500",
        subtleAccent:
          "bg-[#167D8D]/10 dark:bg-[#167D8D]/20 text-[#167D8D] dark:text-[#B9E4E8] border border-[#167D8D]/25 hover:bg-[#167D8D]/20",
      },
      size: {
        sm: "h-7 px-2.5 text-[11px]",
        default: "h-8 px-3.5 text-xs font-medium",
        lg: "h-9 px-4 text-xs font-semibold",
        icon: "h-8 w-8 p-0",
        iconSm: "h-7 w-7 p-0",
      },
    },
    defaultVariants: {
      variant: "default",
      size: "default",
    },
  }
);

export interface ButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> {
  asChild?: boolean;
  loading?: boolean;
}

const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  (
    {
      className,
      variant,
      size,
      asChild = false,
      loading = false,
      children,
      disabled,
      ...props
    },
    ref
  ) => {
    const Comp = asChild ? Slot : "button";
    return (
      <Comp
        className={cn(buttonVariants({ variant, size, className }))}
        ref={ref}
        disabled={disabled || loading}
        {...props}
      >
        {loading ? (
          <span className="flex items-center gap-1.5">
            <svg
              className="h-3.5 w-3.5 animate-spin text-current"
              xmlns="http://www.w3.org/2000/svg"
              fill="none"
              viewBox="0 0 24 24"
              aria-hidden="true"
            >
              <circle
                className="opacity-25"
                cx="12"
                cy="12"
                r="10"
                stroke="currentColor"
                strokeWidth="4"
              />
              <path
                className="opacity-75"
                fill="currentColor"
                d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
              />
            </svg>
            <span>{children}</span>
          </span>
        ) : (
          children
        )}
      </Comp>
    );
  }
);
Button.displayName = "Button";

export { Button, buttonVariants };
