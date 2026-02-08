import { cn, formatNumber, formatCurrency, formatPercent } from '@/lib/utils';

interface MetricCardProps {
  title: string;
  value: number;
  format?: 'number' | 'currency' | 'percent';
  decimals?: number;
  subtitle?: string;
  change?: number;
  icon?: React.ReactNode;
  className?: string;
}

export function MetricCard({
  title,
  value,
  format = 'number',
  decimals = 2,
  subtitle,
  change,
  icon,
  className,
}: MetricCardProps) {
  const formatValue = () => {
    switch (format) {
      case 'currency':
        return formatCurrency(value, decimals);
      case 'percent':
        return formatPercent(value, decimals);
      default:
        return formatNumber(value, decimals);
    }
  };

  const isPositive = change && change >= 0;

  return (
    <div className={cn(
      "bg-card border border-border/50 rounded-2xl p-5",
      className
    )}>
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm text-muted-foreground mb-1">{title}</p>
          <p className="text-2xl font-semibold tabular-nums tracking-tight">
            {formatValue()}
          </p>
          {subtitle && (
            <p className="text-xs text-muted-foreground mt-1">{subtitle}</p>
          )}
          {change !== undefined && (
            <p className={cn(
              "text-xs font-medium mt-2 tabular-nums",
              isPositive ? "text-teal-600 dark:text-teal-400" : "text-rose-600 dark:text-rose-400"
            )}>
              {isPositive ? '+' : ''}{change.toFixed(2)}%
            </p>
          )}
        </div>
        {icon && (
          <div className="p-2 bg-secondary rounded-xl">
            {icon}
          </div>
        )}
      </div>
    </div>
  );
}
