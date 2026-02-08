import {
  LineChart as ReLineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Area,
  ReferenceLine,
} from 'recharts';

interface LineChartProps {
  data: { date: string; value: number; [key: string]: unknown }[];
  height?: number;
  dataKey?: string;
  strokeColor?: string;
  showArea?: boolean;
  showGrid?: boolean;
  referenceLines?: { y: number; label?: string; color?: string }[];
  yAxisFormatter?: (value: number) => string;
  xAxisFormatter?: (value: string) => string;
}

interface TooltipPayloadItem {
  name: string;
  value: number;
  color: string;
}

const CustomTooltip = ({ 
  active, 
  payload, 
  label,
  yAxisFormatter = (v: number) => v.toString()
}: { 
  active?: boolean; 
  payload?: TooltipPayloadItem[]; 
  label?: string;
  yAxisFormatter?: (value: number) => string;
}) => {
  if (active && payload && payload.length) {
    return (
      <div className="bg-card border border-border rounded-xl p-3 shadow-lg">
        <p className="text-sm font-medium mb-1">{label}</p>
        {payload.map((entry: TooltipPayloadItem, index: number) => (
          <div key={index} className="flex items-center gap-2 text-xs">
            <div 
              className="w-2 h-2 rounded-full" 
              style={{ backgroundColor: entry.color }}
            />
            <span className="text-muted-foreground">{entry.name}:</span>
            <span className="tabular-nums font-medium">{yAxisFormatter(entry.value)}</span>
          </div>
        ))}
      </div>
    );
  }
  return null;
};

export function LineChart({
  data,
  height = 300,
  dataKey = 'value',
  strokeColor = '#2F8E92',
  showArea = false,
  showGrid = true,
  referenceLines = [],
  yAxisFormatter = (v) => v.toFixed(2),
  xAxisFormatter = (v) => v,
}: LineChartProps) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <ReLineChart data={data} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
        <defs>
          {showArea && (
            <linearGradient id={`gradient-${dataKey}`} x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor={strokeColor} stopOpacity={0.2}/>
              <stop offset="95%" stopColor={strokeColor} stopOpacity={0}/>
            </linearGradient>
          )}
        </defs>
        
        {showGrid && (
          <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" opacity={0.5} />
        )}
        
        <XAxis 
          dataKey="date"
          tick={{ fontSize: 11, fill: 'hsl(var(--muted-foreground))' }}
          tickFormatter={xAxisFormatter}
          axisLine={{ stroke: 'hsl(var(--border))' }}
          tickLine={false}
        />
        
        <YAxis 
          tick={{ fontSize: 11, fill: 'hsl(var(--muted-foreground))' }}
          tickFormatter={yAxisFormatter}
          axisLine={false}
          tickLine={false}
          width={60}
        />
        
        <Tooltip content={<CustomTooltip yAxisFormatter={yAxisFormatter} />} />
        
        {referenceLines.map((line, index) => (
          <ReferenceLine 
            key={index}
            y={line.y} 
            stroke={line.color || 'hsl(var(--muted-foreground))'}
            strokeDasharray="5 5"
            label={line.label}
          />
        ))}
        
        {showArea && (
          <Area
            type="monotone"
            dataKey={dataKey}
            stroke="none"
            fill={`url(#gradient-${dataKey})`}
          />
        )}
        
        <Line
          type="monotone"
          dataKey={dataKey}
          stroke={strokeColor}
          strokeWidth={2}
          dot={false}
          activeDot={{ r: 4, strokeWidth: 0 }}
        />
      </ReLineChart>
    </ResponsiveContainer>
  );
}
