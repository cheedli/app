import { Sparkline } from '@/components/charts/Sparkline';
import { ChangeBadge } from './ChangeBadge';
import { cn, formatNumber } from '@/lib/utils';
import type { Stock } from '@/types';

interface StockRowProps {
  stock: Stock;
  isSelected?: boolean;
  onClick?: () => void;
  showSparkline?: boolean;
  className?: string;
}

export function StockRow({
  stock,
  isSelected = false,
  onClick,
  showSparkline = true,
  className,
}: StockRowProps) {
  return (
    <div
      onClick={onClick}
      className={cn(
        "flex items-center justify-between p-3 rounded-xl cursor-pointer transition-colors",
        "hover:bg-secondary/50",
        isSelected && "bg-secondary",
        className
      )}
    >
      <div className="flex items-center gap-3">
        <div className={cn(
          "w-1 h-8 rounded-full",
          isSelected ? "bg-teal-500" : "bg-transparent"
        )} />
        <div>
          <p className="font-semibold text-sm">{stock.ticker}</p>
          <p className="text-xs text-muted-foreground truncate max-w-[120px]">
            {stock.name}
          </p>
        </div>
      </div>
      
      <div className="flex items-center gap-4">
        {showSparkline && (
          <div className="w-16">
            <Sparkline 
              data={stock.sparkline} 
              width={64} 
              height={20}
            />
          </div>
        )}
        
        <div className="text-right">
          <p className="font-medium tabular-nums text-sm">
            {formatNumber(stock.lastPrice, 2)}
          </p>
          <ChangeBadge 
            value={stock.changePercent} 
            showIcon={false} 
            size="sm"
          />
        </div>
      </div>
    </div>
  );
}
