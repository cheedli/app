import { TrendingUp, TrendingDown } from 'lucide-react';
import { cn, formatNumber } from '@/lib/utils';

interface MarketTapeItem {
  ticker: string;
  price: number;
  change: number;
}

interface MarketTapeProps {
  items: MarketTapeItem[];
  className?: string;
}

export function MarketTape({ items, className }: MarketTapeProps) {
  // Duplicate items for seamless loop
  const duplicatedItems = [...items, ...items];

  return (
    <div className={cn(
      "relative overflow-hidden bg-card border border-border/50 rounded-2xl py-3",
      className
    )}>
      <div className="flex animate-ticker whitespace-nowrap">
        {duplicatedItems.map((item, index) => {
          const isPositive = item.change >= 0;
          return (
            <div
              key={`${item.ticker}-${index}`}
              className="inline-flex items-center gap-2 px-4 border-r border-border/50"
            >
              <span className="font-semibold text-sm text-foreground">
                {item.ticker}
              </span>
              <span className="tabular-nums text-sm">
                {formatNumber(item.price, 2)}
              </span>
              <span className={cn(
                "inline-flex items-center gap-0.5 text-xs font-medium tabular-nums",
                isPositive ? "text-teal-600 dark:text-teal-400" : "text-rose-600 dark:text-rose-400"
              )}>
                {isPositive ? (
                  <TrendingUp size={12} />
                ) : (
                  <TrendingDown size={12} />
                )}
                {isPositive ? '+' : ''}{item.change.toFixed(2)}%
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
