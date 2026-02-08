import { Droplets } from 'lucide-react';
import { cn } from '@/lib/utils';

interface LiquidityBadgeProps {
  level: 'high' | 'medium' | 'low';
  showIcon?: boolean;
  size?: 'sm' | 'md';
  className?: string;
}

export function LiquidityBadge({ 
  level, 
  showIcon = true, 
  size = 'md',
  className 
}: LiquidityBadgeProps) {
  const labels = {
    high: 'Élevée',
    medium: 'Moyenne',
    low: 'Faible',
  };
  
  const sizeClasses = {
    sm: 'text-xs px-1.5 py-0.5 gap-1',
    md: 'text-sm px-2 py-1 gap-1.5',
  };

  return (
    <span
      className={cn(
        'inline-flex items-center rounded-lg font-medium',
        level === 'high' && 'bg-teal-100 text-teal-700 dark:bg-teal-900/30 dark:text-teal-300',
        level === 'medium' && 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-300',
        level === 'low' && 'bg-rose-100 text-rose-700 dark:bg-rose-900/30 dark:text-rose-300',
        sizeClasses[size],
        className
      )}
    >
      {showIcon && <Droplets size={size === 'sm' ? 10 : 12} />}
      {labels[level]}
    </span>
  );
}
