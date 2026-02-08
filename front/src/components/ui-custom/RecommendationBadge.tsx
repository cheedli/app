import { ArrowUp, ArrowDown, Minus } from 'lucide-react';
import { cn } from '@/lib/utils';

interface RecommendationBadgeProps {
  recommendation: 'buy' | 'sell' | 'hold';
  showIcon?: boolean;
  size?: 'sm' | 'md' | 'lg';
  className?: string;
}

export function RecommendationBadge({ 
  recommendation, 
  showIcon = true, 
  size = 'md',
  className 
}: RecommendationBadgeProps) {
  const labels = {
    buy: 'Acheter',
    sell: 'Vendre',
    hold: 'Conserver',
  };
  
  const icons = {
    buy: ArrowUp,
    sell: ArrowDown,
    hold: Minus,
  };
  
  const sizeClasses = {
    sm: 'text-xs px-2 py-0.5 gap-1',
    md: 'text-sm px-3 py-1 gap-1.5',
    lg: 'text-base px-4 py-2 gap-2',
  };
  
  const Icon = icons[recommendation];

  return (
    <span
      className={cn(
        'inline-flex items-center rounded-xl font-semibold',
        recommendation === 'buy' && 'bg-teal-100 text-teal-700 dark:bg-teal-900/30 dark:text-teal-300',
        recommendation === 'sell' && 'bg-rose-100 text-rose-700 dark:bg-rose-900/30 dark:text-rose-300',
        recommendation === 'hold' && 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-300',
        sizeClasses[size],
        className
      )}
    >
      {showIcon && <Icon size={size === 'sm' ? 12 : size === 'md' ? 14 : 16} />}
      {labels[recommendation]}
    </span>
  );
}
