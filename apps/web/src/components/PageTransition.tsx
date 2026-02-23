import type { ReactNode } from "react";

interface PageTransitionProps {
  children: ReactNode;
  className?: string;
}

/**
 * Wraps a page in a lightweight fade + slide-up entrance animation.
 * Defined in index.css as `animate-page-in`.
 */
export function PageTransition({ children, className = "" }: PageTransitionProps) {
  return (
    <div className={`animate-page-in ${className}`}>
      {children}
    </div>
  );
}
