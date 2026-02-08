import { Smile, Meh, Frown } from 'lucide-react';
import { cn } from '@/lib/utils';

interface SentimentBadgeProps {
  sentiment: 'positive' | 'neutral' | 'negative';
  showIcon?: boolean;
  size?: 'sm' | 'md';
  className?: string;
}

export function SentimentBadge({ 
  sentiment, 
  showIcon = true, 
  size = 'md',
  className 
}: SentimentBadgeProps) {
  const labels = {
    positive: 'Positif',
    neutral: 'Neutre',
    negative: 'Négatif',
  };
  
  const icons = {
    positive: Smile,
    neutral: Meh,
    negative: Frown,
  };
  
  const sizeClasses = {
    sm: 'text-xs px-1.5 py-0.5 gap-1',
    md: 'text-sm px-2 py-1 gap-1.5',
  };
  
  const Icon = icons[sentiment];

  return (
    <span
      className={cn(
        'inline-flex items-center rounded-lg font-medium',
        sentiment === 'positive' && 'bg-teal-100 text-teal-700 dark:bg-teal-900/30 dark:text-teal-300',
        sentiment === 'neutral' && 'bg-gray-100 text-gray-700 dark:bg-gray-800 dark:text-gray-300',
        sentiment === 'negative' && 'bg-rose-100 text-rose-700 dark:bg-rose-900/30 dark:text-rose-300',
        sizeClasses[size],
        className
      )}
    >
      {showIcon && <Icon size={size === 'sm' ? 12 : 14} />}
      {labels[sentiment]}
    </span>
  );
}
