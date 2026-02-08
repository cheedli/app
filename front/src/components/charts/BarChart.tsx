import {
  BarChart as ReBarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from 'recharts';

interface DataItem {
  name: string;
  value: number;
  [key: string]: unknown;
}

interface BarChartProps {
  data: DataItem[];
  height?: number;
  dataKey?: string;
  color?: string;
  showGrid?: boolean;
  yAxisFormatter?: (value: number) => string;
  xAxisFormatter?: (value: string) => string;
  getColor?: (entry: DataItem) => string;
}

const CustomTooltip = ({ 
  active, 
  payload, 
  label,
  yAxisFormatter = (v: number) => v.toString()
}: { 
  active?: boolean; 
  payload?: Array<{ value: number }>; 
  label?: string;
  yAxisFormatter?: (value: number) => string;
}) => {
  if (active && payload && payload.length) {
    const value = payload[0].value;
    return (
      <div className="bg-card border border-border rounded-xl p-3 shadow-lg">
        <p className="text-sm font-medium mb-1">{label}</p>
        <p className="text-xs text-muted-foreground">
          Valeur: <span className="tabular-nums font-medium">{yAxisFormatter(value)}</span>
        </p>
      </div>
    );
  }
  return null;
};

export function BarChart({
  data,
  height = 300,
  dataKey = 'value',
  color = '#2F8E92',
  showGrid = true,
  yAxisFormatter = (v) => v.toString(),
  xAxisFormatter = (v) => v,
  getColor,
}: BarChartProps) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <ReBarChart data={data} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
        {showGrid && (
          <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" opacity={0.5} />
        )}
        
        <XAxis 
          dataKey="name"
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
        
        <Bar dataKey={dataKey} radius={[4, 4, 0, 0]}>
          {data.map((entry, index) => (
            <Cell 
              key={`cell-${index}`} 
              fill={getColor ? getColor(entry) : color}
            />
          ))}
        </Bar>
      </ReBarChart>
    </ResponsiveContainer>
  );
}
