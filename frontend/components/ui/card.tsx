import * as React from "react";
import { cn } from "@/lib/utils";

const Card = React.forwardRef<
  HTMLDivElement,
  React.HTMLAttributes<HTMLDivElement> & {
    variant?: "default" | "subtle" | "inset" | "liquid" | "translucent" | "elevated" | "warning";
  }
>(({ className, variant = "default", ...props }, ref) => {
  const variantStyles = {
    default: "bg-white dark:bg-[#0C253B] border border-[#D5DFE6] dark:border-[#143954] shadow-xs",
    subtle: "bg-[#F8FAFC] dark:bg-[#092033] border border-[#D5DFE6] dark:border-[#143954]",
    inset: "bg-[#EEEEEE] dark:bg-[#092033] border border-[#D5DFE6] dark:border-[#143954]",
    liquid: "bg-white/80 dark:bg-[#0C253B]/80 backdrop-blur-md border border-[#B9E4E8]/30 dark:border-[#B9E4E8]/20 shadow-md",
    translucent: "bg-[#F8FAFC]/70 dark:bg-[#0C253B]/70 backdrop-blur-sm border border-[#D5DFE6] dark:border-[#143954]",
    elevated: "bg-white dark:bg-[#123049] border border-[#B9E4E8]/40 dark:border-[#1D5076] shadow-lg",
    warning: "bg-amber-50 dark:bg-amber-950/40 border border-amber-300 dark:border-amber-700/50 text-amber-900 dark:text-amber-200",
  };

  return (
    <div
      ref={ref}
      className={cn(
        "rounded-xl text-[#071B2B] dark:text-[#EEEEEE] transition-all duration-200",
        variantStyles[variant],
        className
      )}
      {...props}
    />
  );
});
Card.displayName = "Card";

const CardHeader = React.forwardRef<
  HTMLDivElement,
  React.HTMLAttributes<HTMLDivElement>
>(({ className, ...props }, ref) => (
  <div
    ref={ref}
    className={cn("flex flex-col space-y-1.5 p-5 pb-3 border-b border-[#D5DFE6]/70 dark:border-[#143954]", className)}
    {...props}
  />
));
CardHeader.displayName = "CardHeader";

const CardTitle = React.forwardRef<
  HTMLParagraphElement,
  React.HTMLAttributes<HTMLHeadingElement>
>(({ className, ...props }, ref) => (
  <h3
    ref={ref}
    className={cn(
      "text-sm font-semibold tracking-wide text-[#071B2B] dark:text-[#EEEEEE] leading-snug",
      className
    )}
    {...props}
  />
));
CardTitle.displayName = "CardTitle";

const CardDescription = React.forwardRef<
  HTMLParagraphElement,
  React.HTMLAttributes<HTMLParagraphElement>
>(({ className, ...props }, ref) => (
  <p
    ref={ref}
    className={cn("text-xs text-[#436B84] dark:text-[#7FAABF] leading-relaxed", className)}
    {...props}
  />
));
CardDescription.displayName = "CardDescription";

const CardContent = React.forwardRef<
  HTMLDivElement,
  React.HTMLAttributes<HTMLDivElement>
>(({ className, ...props }, ref) => (
  <div ref={ref} className={cn("p-5 pt-4", className)} {...props} />
));
CardContent.displayName = "CardContent";

const CardFooter = React.forwardRef<
  HTMLDivElement,
  React.HTMLAttributes<HTMLDivElement>
>(({ className, ...props }, ref) => (
  <div
    ref={ref}
    className={cn("flex items-center p-5 pt-0 border-t border-[#D5DFE6]/70 dark:border-[#143954] mt-4", className)}
    {...props}
  />
));
CardFooter.displayName = "CardFooter";

export { Card, CardHeader, CardFooter, CardTitle, CardDescription, CardContent };
