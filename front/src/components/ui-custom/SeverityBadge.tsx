import { AlertCircle, AlertTriangle, Info, ShieldAlert } from 'lucide-react';
import { cn } from '@/lib/utils';

interface SeverityBadgeProps {
  severity: 'low' | 'medium' | 'high' | 'critical';
  showIcon?: boolean;
  size?: 'sm' | 'md';
  className?: string;
}

export function SeverityBadge({ 
  severity, 
  showIcon = true, 
  size = 'md',
  className 
}: SeverityBadgeProps) {
  const labels = {
    low: 'Faible',
    medium: 'Moyen',
    high: 'Élevé',
    critical: 'Critique',
  };
  
  const icons = {
    low: Info,
    medium: AlertCircle,
    high: AlertTriangle,
    critical: ShieldAlert,
  };
  
  const sizeClasses = {
    sm: 'text-xs px-1.5 py-0.5 gap-1',
    md: 'text-sm px-2 py-1 gap-1.5',
  };
  
  const Icon = icons[severity];

  return (
    <span
      className={cn(
        'inline-flex items-center rounded-lg font-medium',
        severity === 'critical' && 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-300',
        severity === 'high' && 'bg-orange-100 text-orange-700 dark:bg-orange-900/30 dark:text-orange-300',
        severity === 'medium' && 'bg-yellow-100 text-yellow-700 dark:bg-yellow-900/30 dark:text-yellow-300',
        severity === 'low' && 'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-300',
        sizeClasses[size],
        className
      )}
    >
      {showIcon && <Icon size={size === 'sm' ? 12 : 14} />}
      {labels[severity]}
    </span>
  );
}
