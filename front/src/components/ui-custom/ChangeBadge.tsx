import { TrendingUp, TrendingDown, Minus } from 'lucide-react';
import { cn } from '@/lib/utils';
import { formatPercent } from '@/lib/utils';

interface ChangeBadgeProps {
  value: number;
  showIcon?: boolean;
  size?: 'sm' | 'md' | 'lg';
  className?: string;
}

export function ChangeBadge({ 
  value, 
  showIcon = true, 
  size = 'md',
  className 
}: ChangeBadgeProps) {
  const isPositive = value > 0;
  const isNeutral = value === 0;
  
  const sizeClasses = {
    sm: 'text-xs px-1.5 py-0.5 gap-0.5',
    md: 'text-sm px-2 py-1 gap-1',
    lg: 'text-base px-3 py-1.5 gap-1.5',
  };
  
  const iconSizes = {
    sm: 12,
    md: 14,
    lg: 16,
  };

  return (
    <span
      className={cn(
        'inline-flex items-center rounded-lg font-medium tabular-nums',
        isPositive && 'bg-teal-100 text-teal-700 dark:bg-teal-900/30 dark:text-teal-300',
        isNeutral && 'bg-gray-100 text-gray-700 dark:bg-gray-800 dark:text-gray-300',
        !isPositive && !isNeutral && 'bg-rose-100 text-rose-700 dark:bg-rose-900/30 dark:text-rose-300',
        sizeClasses[size],
        className
      )}
    >
      {showIcon && (
        isPositive ? (
          <TrendingUp size={iconSizes[size]} />
        ) : isNeutral ? (
          <Minus size={iconSizes[size]} />
        ) : (
          <TrendingDown size={iconSizes[size]} />
        )
      )}
      {formatPercent(value)}
    </span>
  );
}
